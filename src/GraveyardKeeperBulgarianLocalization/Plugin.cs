using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using BepInEx;
using HarmonyLib;
using UnityEngine;

namespace GraveyardKeeperBulgarianLocalization
{
    [BepInPlugin(Id, "Graveyard Keeper Bulgarian Localization", Version)]
    public sealed class Plugin : BaseUnityPlugin
    {
        public const string Id = "actepukc.graveyardkeeper.bulgarian";
        public const string Version = "0.0.12";
        private const string Bulgarian = "bg";
        private const string DisplayName = "Български";
        private static Plugin instance;
        private static Dictionary<string, string> replacements;
        private static GJL bgResource;
        private static readonly FieldInfo CurrentLanguage = AccessTools.Field(typeof(GJL), "cur_lng");
        private Harmony harmony;
        private bool coreReady;

        private void Awake()
        {
            instance = this;
            try
            {
                var directory = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
                replacements = LoadLabels(Path.Combine(directory, "translations", "labels.txt"));
                if (replacements.Count == 0)
                    throw new InvalidDataException("No Bulgarian labels were loaded.");
                if (CurrentLanguage == null || AccessTools.Method(typeof(GJL), "LoadLanguageResource", new[] { typeof(string) }) == null)
                    throw new MissingMemberException("Unexpected localization API.");
                // Install the guarded loading hook before making the option selectable.
                harmony = new Harmony(Id);
                harmony.Patch(AccessTools.Method(typeof(GJL), "LoadLanguageResource", new[] { typeof(string) }),
                    prefix: new HarmonyMethod(typeof(Plugin), nameof(LoadLanguagePrefix)));
                try { RegisterLanguage(); }
                catch
                {
                    harmony.UnpatchSelf();
                    throw;
                }
                coreReady = true;
                Logger.LogInfo($"Bulgarian localization {Version}: {replacements.Count} labels; language option registered.");
            }
            catch (Exception e)
            {
                Logger.LogError("Bulgarian pilot initialization failed; original game localization retained: " + e);
            }
        }

        private void Start()
        {
            if (!coreReady) return;
            try
            {
                if (Config.Bind("Compatibility", "TranslateSupportedMods", true,
                    "Translate selected UI labels from supported optional mods when Bulgarian is active.").Value)
                {
                    OptionalModTextPatches.Install(Id,
                        () => bgResource != null && ReferenceEquals(CurrentLanguage.GetValue(null), bgResource),
                        Logger);
                }
            }
            catch (Exception ex)
            {
                Logger.LogWarning("Optional mod translation skipped: " + ex.GetType().Name);
            }
        }
        private static void RegisterLanguage()
        {
            var fields = new[]
            {
                AccessTools.Field(typeof(GJL), "LANGUAGES"),
                AccessTools.Field(typeof(GJL), "AVAILABLE_LOCALES"),
                AccessTools.Field(typeof(GJL), "AVAILABLE_LOCALE_NAMES")
            };
            if (fields.Any(x => x == null)) throw new MissingFieldException("Native language selector fields missing.");
            var old = fields.Select(x => (string[])x.GetValue(null)).ToArray();
            if (old.Any(x => x == null) || old[1].Length != old[2].Length ||
                !old[0].Contains("en") || !old[1].Contains("en"))
                throw new InvalidDataException("Native language selector arrays have unexpected shape.");
            if (old[0].Contains(Bulgarian) || old[1].Contains(Bulgarian))
                throw new InvalidOperationException("Another plugin already registered bg; will not override it.");
            var next = new[] {
                old[0].Concat(new[] { Bulgarian }).ToArray(),
                old[1].Concat(new[] { Bulgarian }).ToArray(),
                old[2].Concat(new[] { DisplayName }).ToArray()
            };
            int changed = 0;
            try
            {
                for (int i = 0; i < fields.Length; ++i)
                {
                    fields[i].SetValue(null, next[i]);
                    changed++;
                    if (!ReferenceEquals(fields[i].GetValue(null), next[i]))
                        throw new InvalidOperationException("Language selector array verification failed.");
                }
            }
            catch
            {
                for (int i = changed - 1; i >= 0; --i) fields[i].SetValue(null, old[i]);
                throw;
            }
        }

        private static bool LoadLanguagePrefix(string lng_id)
        {
            if (!string.Equals(lng_id, Bulgarian, StringComparison.Ordinal)) return true;
            try
            {
                if (bgResource == null)
                {
                    var original = Resources.Load<GJL>("Locales/lng_en");
                    if (original == null) throw new InvalidOperationException("English GJL resource not found.");
                    // Only the clone receives the new locale and overrides.
                    var clone = UnityEngine.Object.Instantiate(original);
                    try
                    {
                        clone.name = "lng_bg_pilot";
                        clone.id = Bulgarian;
                        clone.dict = new Dictionary<string, string>();
                        clone.InitHashDictionary();
                        if (clone.dict.Count < replacements.Count)
                            throw new InvalidDataException("Unexpected English resource size.");
                        foreach (var pair in replacements)
                        {
                            if (!clone.dict.ContainsKey(pair.Key))
                                throw new InvalidDataException("Missing source key: " + pair.Key);
                            if (clone.aliases_1.Contains(pair.Key))
                                throw new InvalidDataException("Pilot key is shadowed by a native alias: " + pair.Key);
                        }
                        foreach (var pair in replacements) clone.dict[pair.Key] = pair.Value;
                        bgResource = clone;
                    }
                    catch
                    {
                        UnityEngine.Object.Destroy(clone);
                        throw;
                    }
                }
                CurrentLanguage.SetValue(null, bgResource);
                NativeFontExtension.TryApply(instance.Logger);
                instance.Logger.LogInfo($"Loaded bg pilot: {replacements.Count}/{bgResource.dict.Count} overrides, remaining entries English.");
                return false;
            }
            catch (Exception e)
            {
                instance.Logger.LogError("BG load failed; falling back to native English: " + e);
                // Vanilla LoadLanguageResource("bg") falls back to en if the resource is absent.
                return true;
            }
        }

        internal static Dictionary<string, string> LoadLabels(string path)
        {
            var labels = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (string line in File.ReadAllLines(path, new UTF8Encoding(false, true)))
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#", StringComparison.Ordinal)) continue;
                int separator = line.IndexOf('\t');
                if (separator <= 0) throw new InvalidDataException("Malformed label line.");
                string key = line.Substring(0, separator);
                string value = Decode(line.Substring(separator + 1));
                if (string.IsNullOrWhiteSpace(value)) throw new InvalidDataException("Empty translation: " + key);
                labels.Add(key, value);
            }
            return labels;
        }

        private static string Decode(string encoded)
        {
            var result = new StringBuilder(encoded.Length);
            for (int i = 0; i < encoded.Length; i++)
            {
                char c = encoded[i];
                if (c != '\\') { result.Append(c); continue; }
                if (++i >= encoded.Length) throw new InvalidDataException("Truncated label escape.");
                switch (encoded[i])
                {
                    case '\\': result.Append('\\'); break;
                    case 'n': result.Append('\n'); break;
                    case 'r': result.Append('\r'); break;
                    case 't': result.Append('\t'); break;
                    default: throw new InvalidDataException("Invalid label escape.");
                }
            }
            return result.ToString();
        }
    }
}
