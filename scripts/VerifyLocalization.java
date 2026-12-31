import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.metadata.pack.PackMetadataSection;
import net.minecraft.server.packs.repository.PackCompatibility;
import net.minecraft.server.packs.resources.ResourceMetadata;
import ortero.survivalcreativity.com.client.imagination.ImaginationMaterials;

public class VerifyLocalization {
    private static final String LANG = "assets/survivalcreativitymod/lang/";
    private static final String[] ARGS = {"ARG1","ARG2","ARG3","ARG4","ARG5","ARG6","ARG7","ARG8"};
    static void require(boolean value, String message) {
        if (!value) throw new AssertionError(message);
    }
    static Map<String, String> load(ZipFile jar, String file) throws Exception {
        Map<String, String> out = new LinkedHashMap<>();
        try (var is = jar.getInputStream(jar.getEntry(file))) {
            Language.loadFromJson(is, (k,v) -> require(out.put(k,v)==null,"Duplicate language key: "+k));
        }
        return out;
    }
    static void install(Map<String,String> strings, Language original) {
        Language.inject(new Language() {
            public String getOrDefault(String key, String fallback) { return strings.getOrDefault(key,original.getOrDefault(key,fallback)); }
            public boolean has(String key) { return strings.containsKey(key) || original.has(key); }
            public boolean isDefaultRightToLeft() { return false; }
            public FormattedCharSequence getVisualOrder(FormattedText text) { return original.getVisualOrder(text); }
        });
    }
    public static void main(String[] args) throws Exception {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        Language original = Language.getInstance();
        try (var mod = new ZipFile(args[0]); var pack = new ZipFile(args[1])) {
            var en = load(mod,LANG+"en_us.json");
            var zh = load(mod,LANG+"zh_cn.json");
            var rp = load(pack,LANG+"zh_cn.json");
            require(en.size()==287 && en.keySet().equals(zh.keySet()) && zh.equals(rp),"Wrong language key set");
            for (var language : List.of(en, zh)) {
                install(language,original);
                for (var entry : language.entrySet()) {
                    String expected=String.format(Locale.ROOT,entry.getValue(),(Object[])ARGS);
                    String actual=Component.translatable(entry.getKey(),(Object[])ARGS).getString();
                    require(actual.equals(expected),entry.getKey()+": "+actual+" != "+expected);
                }
                // Call the actual recompiled mod methods, including the previous hard-coded paths.
                var unsupported=ImaginationMaterials.Summary.unsupported();
                var empty=new ImaginationMaterials.Summary(List.of(),List.of(),true);
                boolean chinese=language==zh;
                require(unsupported.asClipboardText("Example").equals(chinese?"Example\n（旧版模组保存的创想，无法查看方块清单）":"Example\n(block list unavailable — older mod version)"),"legacy clipboard");
                require(unsupported.asChatMessages("Example").get(0).equals(chinese?"[创想] Example":"[Imagination] Example"),"chat header");
                require(empty.asChatMessages("Example").get(1).equals(chinese?"（没有方块变化）":"(no block changes)"),"empty chat");
                var entry = new ImaginationMaterials.Entry(Component.literal("Example Block"), 2, true, net.minecraft.world.item.ItemStack.EMPTY);
                var breakEntry = new ImaginationMaterials.Entry(Component.literal("Example Block"), 1, false, net.minecraft.world.item.ItemStack.EMPTY);
                var summary=new ImaginationMaterials.Summary(List.of(entry),List.of(breakEntry),true);
                String clipboard=summary.asClipboardText("Example");
                require(clipboard.contains(chinese?"放置：\n-2 Example Block":"Place:\n-2 Example Block"),"place heading");
                require(clipboard.contains(chinese?"破坏：\n+1 Example Block":"Break:\n+1 Example Block"),"break heading");
                Class<?> prefab=Class.forName("ortero.survivalcreativity.com.client.prefab.Prefab");
                var name=prefab.getDeclaredMethod("untitledName");
                name.setAccessible(true);
                require(name.invoke(null).equals(chinese?"未命名预制结构":"Untitled Prefab"),"default prefab name");
            }
            try (var in=pack.getInputStream(pack.getEntry("pack.mcmeta"))) {
                var metadata=ResourceMetadata.fromJsonStream(in).getSection(PackMetadataSection.CLIENT_TYPE).orElseThrow();
                var version=SharedConstants.getCurrentVersion().packVersion(PackType.CLIENT_RESOURCES);
                require(PackCompatibility.forVersion(metadata.supportedFormats(),version)==PackCompatibility.COMPATIBLE,"Resource pack not compatible");
                System.out.println("Resource pack format: "+version);
            }
            System.out.println("PASS: 574 actual game component renders, 12 localized mod-method assertions and pack metadata");
        } finally {
            Language.inject(original);
        }
    }
}
