package local.jiege.ui

import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.nestedscroll.NestedScrollConnection
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.unit.dp
import local.jiege.settings.ModuleSettings
import top.yukonga.miuix.kmp.basic.BasicComponent
import top.yukonga.miuix.kmp.basic.Card
import top.yukonga.miuix.kmp.basic.Icon
import top.yukonga.miuix.kmp.basic.SmallTitle
import top.yukonga.miuix.kmp.icon.MiuixIcons
import top.yukonga.miuix.kmp.icon.basic.ArrowRight
import top.yukonga.miuix.kmp.theme.MiuixTheme
import top.yukonga.miuix.kmp.utils.overScrollVertical

private val LEVELS = listOf(
    Triple(ModuleSettings.SOFT_LIGHT_WEAK_HDF, "Słaby", "HDF"),
    Triple(ModuleSettings.SOFT_LIGHT_MEDIUM_BLACK_MIST, "Średni", "1/4 Black Mist"),
    Triple(ModuleSettings.SOFT_LIGHT_STRONG_WHITE_MIST, "Mocny", "White Mist"),
)

/** 拍摄 tab section: the entry to the physical soft light page. */
private val XPAN_CLEAN = listOf(
    ModuleSettings.XPAN_CLEAN_SMALL_MASK to "Wyłącz maskę małego wizjera",
    ModuleSettings.XPAN_CLEAN_LARGE_MASK to "Wyłącz maskę dużego wizjera",
    ModuleSettings.XPAN_CLEAN_ANIMATION to "Wyłącz animację wywoływania",
)

internal fun LazyListScope.softLightItems(store: SettingsStore, cardModifier: Modifier, onOpen: () -> Unit, onOpenXpanClean: () -> Unit) {
    item(key = "experimental") {
        val replaced = LEVELS.filter { store.get(it.first) }.joinToString(", ") { "${it.second}: ${it.third}" }
        SmallTitle(text = "Funkcje eksperymentalne")
        Card(modifier = cardModifier) {
            BasicComponent(
                title = "Fizyczna dyfuzja Master",
                summary = replaced.ifEmpty { "Wyłączone" },
                endActions = { Icon(imageVector = MiuixIcons.Basic.ArrowRight, contentDescription = null, tint = MiuixTheme.colorScheme.onSurfaceVariantSummary) },
                onClick = onOpen,
            )
            SettingSwitch(store = store, key = ModuleSettings.MASTER_PORTRA_PHYSICAL, title = "Fizyczna klisza Portra",
                summary = "Symuluje rozproszenie, halację i krawędzie Kodak Portra 400 na podstawie pomiarów ostrości (tylko gotowe zdjęcia)")
            SettingSwitch(store = store, key = ModuleSettings.XPAN_DEVELOPING_LIVE, title = "Znak wodny wywoływania XPan",
                summary = "Zapisuje zdjęcia XPan jako Live Photo z animacją wywoływania negatywu")
            val cleaned = XPAN_CLEAN.filter { store.get(it.first) }.joinToString(", ") { it.second.removePrefix("Wyłącz ") }
            BasicComponent(
                title = "Czysty wizjer XPan",
                summary = if (cleaned.isEmpty()) "Wyłączone" else "Wyłączono: $cleaned",
                endActions = { Icon(imageVector = MiuixIcons.Basic.ArrowRight, contentDescription = null, tint = MiuixTheme.colorScheme.onSurfaceVariantSummary) },
                onClick = onOpenXpanClean,
            )
        }
    }
}

/** The physical soft light page: each stock soft light level can be replaced on its own. */
@Composable
internal fun SoftLightScreen(padding: PaddingValues, nestedScroll: NestedScrollConnection, store: SettingsStore) {
    val cardModifier = Modifier.padding(horizontal = 12.dp).padding(bottom = 12.dp)
    LazyColumn(
        modifier = Modifier.fillMaxSize().overScrollVertical().nestedScroll(nestedScroll),
        contentPadding = PaddingValues(top = padding.calculateTopPadding(), bottom = padding.calculateBottomPadding()),
    ) {
        item(key = "levels") {
            Card(modifier = cardModifier) {
                for ((key, level, filter) in LEVELS) {
                    SettingSwitch(store = store, key = key, title = "Poziom ${level}: symulacja ${filter}")
                }
            }
        }
        item(key = "fusion") {
            Card(modifier = cardModifier) {
                SettingSwitch(
                    store = store,
                    key = ModuleSettings.SOFT_LIGHT_NO_LOCAL_CONTRAST,
                    title = "Wyłącz wzmocnienie kontrastu",
                    summary = "Efekt bliższy fizycznemu filtrowi kosztem części przejrzystości",
                )
            }
        }
    }
}

/** XPan 取景净化: the small (framed) and large (full screen) viewfinder masks and the developing animation. */
@Composable
internal fun XpanCleanScreen(padding: PaddingValues, nestedScroll: NestedScrollConnection, store: SettingsStore) {
    val cardModifier = Modifier.padding(horizontal = 12.dp).padding(bottom = 12.dp)
    LazyColumn(
        modifier = Modifier.fillMaxSize().overScrollVertical().nestedScroll(nestedScroll),
        contentPadding = PaddingValues(top = padding.calculateTopPadding(), bottom = padding.calculateBottomPadding()),
    ) {
        item(key = "parts") {
            Card(modifier = cardModifier) {
                for ((key, title) in XPAN_CLEAN) {
                    SettingSwitch(store = store, key = key, title = title)
                }
            }
        }
    }
}
