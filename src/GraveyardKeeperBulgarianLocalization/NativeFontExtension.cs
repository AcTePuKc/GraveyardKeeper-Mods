using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using BepInEx.Logging;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Experimental.Rendering;

namespace GraveyardKeeperBulgarianLocalization
{
    /// <summary>Run-time only extension: copy original glyph pixels into transparent unused atlas slots.
    /// No game asset, original glyph, or font file is changed on disk.</summary>
    internal static partial class NativeFontExtension
    {
        private const string ExpectedAssetSha256 = "E576D1B0B4A55C06ED3B067836158D3D2B2A6DD698B56211E305809117108829";
        private const int AtlasSize = 1024;
        private static bool attempted;
        private static Texture2D patchedTexture;
        private static Material patchedMaterial;

        private sealed class GlyphPlan
        {
            internal readonly string FontName;
            internal readonly int Sx, Sy, Sw, Sh, GlyphCount, NewCode;
            internal readonly int[] Base;
            internal readonly int Ax, Ay, Aw, Ah, Dx, Dy, Rise;
            internal GlyphPlan(string fontName, int sx, int sy, int sw, int sh, int count, int newCode,
                int[] @base, int ax, int ay, int aw, int ah, int dx, int dy, int rise)
            {
                FontName = fontName; Sx = sx; Sy = sy; Sw = sw; Sh = sh; GlyphCount = count;
                NewCode = newCode; Base = @base; Ax = ax; Ay = ay; Aw = aw; Ah = ah;
                Dx = dx; Dy = dy; Rise = rise;
            }
        }

        internal static void TryApply(ManualLogSource log)
        {
            if (attempted) return;
            attempted = true;
            UIAtlas atlas = null;
            Material oldMaterial = null;
            Texture2D newTexture = null;
            Material newMaterial = null;
            var oldFonts = new Dictionary<UIFont, BMFont>();
            var newFonts = new Dictionary<UIFont, BMFont>();
            try
            {
                // Plans were generated against the exact installed asset; refuse other builds.
                using (var stream = File.OpenRead(Path.Combine(Application.dataPath, "resources.assets")))
                using (var sha = SHA256.Create())
                {
                    if (BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "") != ExpectedAssetSha256)
                        throw new InvalidDataException("Native font atlas asset fingerprint differs.");
                }

                if ((SystemInfo.copyTextureSupport & CopyTextureSupport.Basic) == 0)
                    throw new NotSupportedException("GPU texture copy is unavailable.");

                // Load native font resources. Also include already-loaded instances referencing the same atlas.
                var fontResources = new Dictionary<string, UIFont>(StringComparer.Ordinal);
                foreach (string name in Plans.Select(x => x.FontName).Distinct())
                {
                    UIFont font = Resources.Load<UIFont>("ngui_fonts/" + name);
                    if (font == null)
                    {
                        var obj = Resources.Load<GameObject>("ngui_fonts/" + name);
                        if (obj != null) font = obj.GetComponent<UIFont>();
                    }
                    // Some Unity builds return only the already-loaded component for prefabs.
                    if (font == null)
                        font = Resources.FindObjectsOfTypeAll<UIFont>().FirstOrDefault(x => x != null && x.name == name);
                    if (font == null || font.atlas == null)
                        throw new InvalidOperationException("Native font resource missing: " + name);
                    if (atlas == null) atlas = font.atlas;
                    if (font.atlas != atlas) throw new InvalidDataException("Expected common native atlas: " + name);
                    fontResources.Add(name, font);
                }

                oldMaterial = atlas.spriteMaterial;
                var source = oldMaterial != null ? oldMaterial.mainTexture as Texture2D : null;
                if (source == null || source.name != "gui_atlas" || source.width != AtlasSize || source.height != AtlasSize ||
                    source.format != TextureFormat.RGBA32 || source.mipmapCount != 1)
                    throw new InvalidDataException("Native font atlas format differs.");

                foreach (var group in Plans.GroupBy(x => x.FontName))
                {
                    UIFont canonical = fontResources[group.Key];
                    var candidates = Resources.FindObjectsOfTypeAll<UIFont>()
                        .Where(x => x != null && x.atlas == atlas && x.name == group.Key)
                        .Concat(new[] { canonical }).Distinct();
                    foreach (var font in candidates)
                    {
                        ValidateFont(font, group.ToArray());
                        oldFonts.Add(font, font.bmFont);
                        var replacement = CopyFont(font.bmFont);
                        foreach (var plan in group) AddGlyph(replacement, plan);
                        newFonts.Add(font, replacement);
                    }
                }

                // Instantiate(non-readable Texture2D) can silently produce a 0×0 texture in Unity 2020.
                // Allocate explicit matching GPU storage, discard the CPU copy before GPU copying.
                newTexture = new Texture2D(source.width, source.height, source.graphicsFormat, TextureCreationFlags.None);
                newTexture.name = "gui_atlas_bg_grave_extension";
                newTexture.hideFlags = HideFlags.DontSave;
                newTexture.filterMode = source.filterMode;
                newTexture.wrapModeU = source.wrapModeU;
                newTexture.wrapModeV = source.wrapModeV;
                newTexture.wrapModeW = source.wrapModeW;
                newTexture.anisoLevel = source.anisoLevel;
                newTexture.mipMapBias = source.mipMapBias;
                newTexture.Apply(false, true);
                if (newTexture.width != source.width || newTexture.height != source.height ||
                    newTexture.graphicsFormat != source.graphicsFormat || newTexture.mipmapCount != source.mipmapCount)
                    throw new InvalidDataException("Allocated font atlas format or dimensions differ.");
                Graphics.CopyTexture(source, newTexture);
                foreach (var plan in Plans)
                {
                    int bw = plan.Base[3], bh = plan.Base[4];
                    // Atlas sprite coords and glyph coords are top-left; Unity region copy uses bottom-left.
                    CopyRect(source, newTexture, plan.Sx + plan.Base[1], plan.Sy + plan.Base[2],
                        bw, bh, plan.Sx + plan.Dx, plan.Sy + plan.Dy + plan.Rise);
                    CopyRect(source, newTexture, plan.Sx + plan.Ax, plan.Sy + plan.Ay,
                        plan.Aw, plan.Ah, plan.Sx + plan.Dx + (bw - plan.Aw) / 2, plan.Sy + plan.Dy);
                }
                VerifyGpuCopies(source, newTexture);
                log.LogInfo("Verified complete GPU atlas pixel diff before swapping material.");
                newMaterial = new Material(oldMaterial);
                newMaterial.name = "gui_atlas_bg_grave_material";
                newMaterial.mainTexture = newTexture;
                newMaterial.hideFlags = HideFlags.DontSave;
                // Commit only after every target and metadata structure was validated.
                foreach (var pair in newFonts) pair.Key.bmFont = pair.Value;
                atlas.spriteMaterial = newMaterial;
                foreach (var pair in newFonts) pair.Key.MarkAsChanged();
                patchedTexture = newTexture; patchedMaterial = newMaterial;
                log.LogInfo($"Native Bulgarian glyph extension applied: {Plans.Length} glyphs / {fontResources.Count} bitmap fonts ({newFonts.Count} instances); atlas cloned, original retained.");
            }
            catch (Exception e)
            {
                // Font failure does not disable the language. Restore existing runtime references.
                try
                {
                    foreach (var p in oldFonts) if (p.Key != null) p.Key.bmFont = p.Value;
                    if (atlas != null && oldMaterial != null && atlas.spriteMaterial != oldMaterial)
                        atlas.spriteMaterial = oldMaterial;
                    foreach (var p in oldFonts) if (p.Key != null) p.Key.MarkAsChanged();
                }
                catch (Exception rollback) { log.LogWarning("Font extension rollback notice: " + rollback.Message); }
                if (newMaterial != null && newMaterial != patchedMaterial) UnityEngine.Object.Destroy(newMaterial);
                if (newTexture != null && newTexture != patchedTexture) UnityEngine.Object.Destroy(newTexture);
                log.LogWarning("Native glyph extension skipped; Bulgarian translation remains active: " + e);
            }
        }

        private static void ValidateFont(UIFont font, GlyphPlan[] plans)
        {
            BMFont bm = font.bmFont;
            var sprite = font.sprite;
            var p = plans[0];
            if (sprite == null || sprite.name != p.FontName ||
                sprite.x != p.Sx || sprite.y != p.Sy || sprite.width != p.Sw || sprite.height != p.Sh ||
                bm.texWidth != p.Sw || bm.texHeight != p.Sh || bm.glyphCount != p.GlyphCount)
                throw new InvalidDataException("Native font geometry mismatch: " + font.name);
            foreach (var plan in plans)
            {
                var b = bm.GetGlyph(plan.Base[0]);
                if (b == null || !GlyphMetrics(b).SequenceEqual(plan.Base) || bm.GetGlyph(plan.NewCode) != null)
                    throw new InvalidDataException("Native font glyph mismatch: " + font.name);
                int w = b.width, h = b.height + plan.Rise;
                if (plan.Dx < 0 || plan.Dy < 0 || plan.Dx+w > p.Sw || plan.Dy+h > p.Sh ||
                    bm.glyphs.Any(g => g.width>0 && g.height>0 && Intersects(plan.Dx,plan.Dy,w,h,g.x,g.y,g.width,g.height)))
                    throw new InvalidDataException("Target glyph overlaps native glyph: " + font.name);
            }
        }

        private static bool Intersects(int x,int y,int w,int h,int a,int b,int c,int d)
            => x<a+c && a<x+w && y<b+d && b<y+h;
        private static int[] GlyphMetrics(BMGlyph g) =>
            new[] { g.index, g.x, g.y, g.width, g.height, g.offsetX, g.offsetY, g.advance, g.channel };

        private static BMGlyph CopyGlyph(BMGlyph g)
        {
            return new BMGlyph { index=g.index, x=g.x, y=g.y, width=g.width, height=g.height,
                offsetX=g.offsetX, offsetY=g.offsetY, advance=g.advance, channel=g.channel,
                kerning=g.kerning == null ? null : new List<int>(g.kerning) };
        }

        private static BMFont CopyFont(BMFont orig)
        {
            var copy = new BMFont { charSize=orig.charSize, baseOffset=orig.baseOffset,
                texWidth=orig.texWidth, texHeight=orig.texHeight, spriteName=orig.spriteName };
            foreach (var g in orig.glyphs) copy.glyphs.Add(CopyGlyph(g));
            return copy;
        }

        private static void AddGlyph(BMFont font, GlyphPlan plan)
        {
            var g = CopyGlyph(font.GetGlyph(plan.Base[0]));
            g.index = plan.NewCode; g.x=plan.Dx; g.y=plan.Dy;
            g.height += plan.Rise; g.offsetY -= plan.Rise;
            // GetGlyph initializes the lookup dictionary before creating this entry.
            var target = font.GetGlyph(g.index, true);
            target.x=g.x; target.y=g.y; target.width=g.width; target.height=g.height;
            target.offsetX=g.offsetX; target.offsetY=g.offsetY; target.advance=g.advance;
            target.channel=g.channel; target.kerning=g.kerning;
        }

        private static void VerifyGpuCopies(Texture2D source, Texture2D target)
        {
            // Graphics.CopyTexture can log errors without throwing. Never publish an unverified texture.
            if (!SystemInfo.supportsAsyncGPUReadback)
                throw new NotSupportedException("GPU readback unavailable; native atlas retained.");
            var beforeRequest = AsyncGPUReadback.Request(source, 0, TextureFormat.RGBA32);
            var afterRequest = AsyncGPUReadback.Request(target, 0, TextureFormat.RGBA32);
            beforeRequest.WaitForCompletion();
            afterRequest.WaitForCompletion();
            if (beforeRequest.hasError || afterRequest.hasError)
                throw new InvalidDataException("GPU atlas readback failed.");
            var rawBefore = beforeRequest.GetData<Color32>();
            var rawAfter = afterRequest.GetData<Color32>();
            var before = rawBefore.ToArray();
            var after = rawAfter.ToArray();
            if (before.Length != AtlasSize*AtlasSize || after.Length != before.Length)
                throw new InvalidDataException("Unexpected GPU atlas readback dimensions.");
            // GPU readback row orientation can vary between APIs. Test both with the same source/destination mapping.
            if (!MatchesExpected(before, after, false) && !MatchesExpected(before, after, true))
                throw new InvalidDataException("GPU atlas pixel verification failed; original atlas retained.");
        }

        private static bool MatchesExpected(Color32[] before, Color32[] actual, bool flip)
        {
            var expected = (Color32[])before.Clone();
            foreach (var p in Plans)
            {
                int bw = p.Base[3], bh = p.Base[4];
                CopyPixels(before, expected, p.Sx+p.Base[1], p.Sy+p.Base[2],
                    bw,bh,p.Sx+p.Dx,p.Sy+p.Dy+p.Rise,flip);
                CopyPixels(before, expected, p.Sx+p.Ax,p.Sy+p.Ay,p.Aw,p.Ah,
                    p.Sx+p.Dx+(bw-p.Aw)/2,p.Sy+p.Dy,flip);
            }
            for (int i=0;i<expected.Length;i++)
            {
                Color32 a=expected[i], b=actual[i];
                if (a.r!=b.r || a.g!=b.g || a.b!=b.b || a.a!=b.a) return false;
            }
            // Assert at least one intended pixel changed; a zero-sized or empty copy cannot pass.
            for (int i=0;i<before.Length;i++)
                if (before[i].a != actual[i].a) return true;
            return false;
        }

        private static void CopyPixels(Color32[] src, Color32[] dst, int x,int y,int w,int h,int dx,int dy,bool flip)
        {
            for (int row=0;row<h;row++)
            {
                int sy=flip?AtlasSize-1-(y+row):y+row;
                int ty=flip?AtlasSize-1-(dy+row):dy+row;
                Array.Copy(src,sy*AtlasSize+x,dst,ty*AtlasSize+dx,w);
            }
        }
        private static void CopyRect(Texture2D src, Texture2D dst, int x, int y, int w, int h, int dx, int dy)
        {
            Graphics.CopyTexture(src, 0, 0, x, src.height-y-h, w, h, dst, 0, 0, dx, dst.height-dy-h);
        }
    }
}
