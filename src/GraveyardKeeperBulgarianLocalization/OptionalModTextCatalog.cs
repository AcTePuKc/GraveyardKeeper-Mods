using System;
using System.Reflection;

namespace GraveyardKeeperBulgarianLocalization
{
    // The catalogue contains our own text and public resource-property identifiers only.
    // No reference to or copy of an optional mod's assembly is required.
    internal static class OptionalModTextCatalog
    {
        internal sealed class Entry
        {
            internal readonly string PluginId, TypeName, Property, ExpectedEnglish, Bulgarian;

            internal Entry(string pluginId, string typeName, string property, string expectedEnglish, string bulgarian)
            {
                PluginId = pluginId;
                TypeName = typeName;
                Property = property;
                ExpectedEnglish = expectedEnglish;
                Bulgarian = bulgarian;
            }
        }

        internal static readonly Entry[] Entries =
        {
            new Entry("p1xel8ted.gyk.wheresmastorage", "WheresMaStorage.lang.strings", "Player",
                "Player", "Играч"),
            new Entry("p1xel8ted.gyk.savenow", "SaveNow.lang.strings", "SaveAreYouSureMenu",
                "Are you sure you want to return to the main menu",
                "Сигурни ли сте, че искате да се върнете в главното меню"),
            new Entry("p1xel8ted.gyk.savenow", "SaveNow.lang.strings", "SaveAreYouSureDesktop",
                "Are you sure you want to exit to desktop",
                "Сигурни ли сте, че искате да излезете от играта"),
            new Entry("p1xel8ted.gyk.savenow", "SaveNow.lang.strings", "SaveProgressSaved",
                "Progress and current location will be saved",
                "Напредъкът и текущото ви местоположение ще бъдат запазени"),
            new Entry("p1xel8ted.gyk.savenow", "SaveNow.lang.strings", "SaveProgressNotSaved",
                "Progress and current location will not be saved",
                "Напредъкът и текущото ви местоположение няма да бъдат запазени")
        };

        // Only unambiguous public static string getters from the known type are eligible.
        internal static MethodInfo ResolveGetter(Type resourceType, string property)
        {
            if (resourceType == null || string.IsNullOrEmpty(property)) return null;
            var prop = resourceType.GetProperty(property, BindingFlags.Public | BindingFlags.Static | BindingFlags.DeclaredOnly);
            if (prop == null || prop.PropertyType != typeof(string) || prop.GetIndexParameters().Length != 0) return null;
            var getter = prop.GetGetMethod();
            return getter != null && getter.IsStatic && !getter.IsGenericMethod && getter.GetParameters().Length == 0
                ? getter : null;
        }

        // Newer releases use a local Shared.Lang.Get(string) in each mod assembly.
        internal static MethodInfo ResolveKeyedGetter(Type resourceType)
        {
            if (resourceType == null) return null;
            var getter = resourceType.GetMethod("Get",
                BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.DeclaredOnly,
                null, new[] { typeof(string) }, null);
            return getter != null && getter.ReturnType == typeof(string) && !getter.IsGenericMethod
                ? getter : null;
        }
        // Verify the known fallback text as well, so a new mod version with changed
        // format/semantics is left alone. No punctuation is appended here.
        internal static string Translate(bool ownBulgarianIsActive, Entry entry, string original)
        {
            return ownBulgarianIsActive && entry != null &&
                string.Equals(original, entry.ExpectedEnglish, StringComparison.Ordinal)
                ? entry.Bulgarian : original;
        }
    }
}