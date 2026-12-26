using System;
using GraveyardKeeperBulgarianLocalization;

internal static class Program
{
    private static int passed;
    private static void Check(bool condition, string name)
    {
        if (!condition) throw new Exception("FAIL " + name);
        Console.WriteLine("PASS " + name);
        passed++;
    }

    public class MockResources
    {
        public static string Player => "Player";
        public static int Wrong => 0;
        public string Instance => "Player";
        private static string Hidden => "Player";
    }
    internal static class ModernResources { internal static string Get(string key) => key; }
    internal static class ChangedResources { internal static int Get(string key) => 1; }
    public static int Main()
    {
        var e = OptionalModTextCatalog.Entries[0];
        Check(OptionalModTextCatalog.ResolveGetter(null, "Player") == null, "absent optional mod type");
        Check(OptionalModTextCatalog.ResolveKeyedGetter(null) == null, "absent modern mod");
        Check(OptionalModTextCatalog.ResolveKeyedGetter(typeof(MockResources)) == null, "no keyed method");
        Check(OptionalModTextCatalog.ResolveKeyedGetter(typeof(ChangedResources)) == null, "invalid keyed return type");
        Check(OptionalModTextCatalog.ResolveKeyedGetter(typeof(ModernResources)) != null, "compatible keyed getter");
        Check(OptionalModTextCatalog.ResolveGetter(typeof(MockResources), "Missing") == null, "changed/missing getter");
        Check(OptionalModTextCatalog.ResolveGetter(typeof(MockResources), "Wrong") == null, "wrong return type");
        Check(OptionalModTextCatalog.ResolveGetter(typeof(MockResources), "Instance") == null, "instance getter skipped");
        Check(OptionalModTextCatalog.ResolveGetter(typeof(MockResources), "Hidden") == null, "nonpublic getter skipped");
        Check(OptionalModTextCatalog.ResolveGetter(typeof(MockResources), "Player") != null, "compatible getter");
        Check(OptionalModTextCatalog.Translate(false, e, "Player") == "Player", "native language unchanged");
        Check(OptionalModTextCatalog.Translate(true, e, "Player") == "Играч", "Bulgarian translation");
        Check(OptionalModTextCatalog.Translate(true, e, "Player ({0})") == "Player ({0})", "future format unchanged");
        Check(OptionalModTextCatalog.Translate(true, e, null) == null, "missing original unchanged");
        foreach (var item in OptionalModTextCatalog.Entries)
        {
            Check(OptionalModTextCatalog.Translate(true, item, item.ExpectedEnglish) == item.Bulgarian,
                "catalogue " + item.Property);
            Check(OptionalModTextCatalog.Translate(false, item, item.ExpectedEnglish) == item.ExpectedEnglish,
                "other language " + item.Property);
        }
        Console.WriteLine($"{passed} checks passed.");
        return 0;
    }
}