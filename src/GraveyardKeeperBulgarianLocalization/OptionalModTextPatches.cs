using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx.Bootstrap;
using BepInEx.Logging;
using HarmonyLib;

namespace GraveyardKeeperBulgarianLocalization
{
    internal static class OptionalModTextPatches
    {
        private static readonly Dictionary<MethodBase, OptionalModTextCatalog.Entry> Installed =
            new Dictionary<MethodBase, OptionalModTextCatalog.Entry>();
        private static readonly Dictionary<MethodBase, Dictionary<string, OptionalModTextCatalog.Entry>> KeyedInstalled =
            new Dictionary<MethodBase, Dictionary<string, OptionalModTextCatalog.Entry>>();
        private static Func<bool> isBulgarian;

        // Called on Unity Start, after Chainloader has loaded all plugins. No hard
        // dependencies or assembly loads. Missing/changed mods simply do not qualify.
        internal static void Install(string ownerId, Func<bool> isOwnBulgarianActive, ManualLogSource logger)
        {
            isBulgarian = isOwnBulgarianActive;
            var harmony = new Harmony(ownerId + ".optional-text");
            var legacyPostfix = new HarmonyMethod(typeof(OptionalModTextPatches), nameof(TranslatePostfix));
            var keyedPostfix = new HarmonyMethod(typeof(OptionalModTextPatches), nameof(TranslateKeyedPostfix));
            int count = 0;
            foreach (var group in OptionalModTextCatalog.Entries.GroupBy(e => e.PluginId))
            {
                try
                {
                    if (!Chainloader.PluginInfos.TryGetValue(group.Key, out var info) ||
                        info.Instance == null)
                        continue;
                    var assembly = info.Instance.GetType().Assembly;

                    // The 2026 releases embed a per-assembly JSON localization reader.
                    // Only scope the hook to the known plugin's own type and known keys.
                    var keyed = OptionalModTextCatalog.ResolveKeyedGetter(assembly.GetType("Shared.Lang", false));
                    if (keyed != null && !KeyedInstalled.ContainsKey(keyed))
                    {
                        var rules = group.ToDictionary(entry => entry.Property, StringComparer.Ordinal);
                        KeyedInstalled.Add(keyed, rules);
                        try
                        {
                            harmony.Patch(keyed, postfix: keyedPostfix);
                            count += rules.Count;
                            logger.LogInfo($"Optional Bulgarian text: {group.Key} keyed localization ({rules.Count} known keys)");
                            continue;
                        }
                        catch (Exception ex)
                        {
                            KeyedInstalled.Remove(keyed);
                            try { harmony.Unpatch(keyed, HarmonyPatchType.Postfix, harmony.Id); }
                            catch { /* optional only */ }
                            logger.LogWarning($"Optional keyed Bulgarian text skipped: {group.Key} ({ex.GetType().Name})");
                        }
                    }

                    // Legacy releases have one generated ResourceManager getter per key.
                    foreach (var entry in group)
                    {
                        MethodInfo getter = null;
                        try
                        {
                            var type = assembly.GetType(entry.TypeName, false);
                            getter = OptionalModTextCatalog.ResolveGetter(type, entry.Property);
                            if (getter == null || Installed.ContainsKey(getter)) continue;
                            Installed.Add(getter, entry);
                            try
                            {
                                harmony.Patch(getter, postfix: legacyPostfix);
                                count++;
                                logger.LogInfo($"Optional Bulgarian text: {entry.PluginId}/{entry.Property}");
                            }
                            catch
                            {
                                Installed.Remove(getter);
                                try { harmony.Unpatch(getter, HarmonyPatchType.Postfix, harmony.Id); }
                                catch { /* optional only */ }
                                throw;
                            }
                        }
                        catch (Exception ex)
                        {
                            logger.LogWarning($"Optional Bulgarian text skipped: {entry.PluginId}/{entry.Property} ({ex.GetType().Name})");
                        }
                    }
                }
                catch (Exception ex)
                {
                    logger.LogWarning($"Optional Bulgarian mod skipped: {group.Key} ({ex.GetType().Name})");
                }
            }
            logger.LogInfo($"Optional Bulgarian texts ready: {count}/{OptionalModTextCatalog.Entries.Length}");
        }

        private static void TranslatePostfix(MethodBase __originalMethod, ref string __result)
        {
            try
            {
                if (isBulgarian == null || !Installed.TryGetValue(__originalMethod, out var entry)) return;
                __result = OptionalModTextCatalog.Translate(isBulgarian(), entry, __result);
            }
            catch { /* Never interrupt an optional mod. */ }
        }

        private static void TranslateKeyedPostfix(MethodBase __originalMethod, string __0, ref string __result)
        {
            try
            {
                if (isBulgarian == null || __0 == null ||
                    !KeyedInstalled.TryGetValue(__originalMethod, out var rules) ||
                    !rules.TryGetValue(__0, out var entry)) return;
                __result = OptionalModTextCatalog.Translate(isBulgarian(), entry, __result);
            }
            catch { /* Never interrupt an optional mod. */ }
        }
    }
}