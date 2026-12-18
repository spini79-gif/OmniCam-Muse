package local.jiege.ui

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.layout.Column
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import local.jiege.settings.ModuleSettings
import top.yukonga.miuix.kmp.basic.Card
import top.yukonga.miuix.kmp.basic.SmallTitle

/**
 * The 照片 card: natural photo mode (a master switch that opens the two features it turns off, both on
 * by default, and the extra softening slider, 0 % = stock) and the 25MP switch.
 */
@Composable
internal fun PhotoSection(store: SettingsStore, cardModifier: Modifier) {
    var natural by remember { mutableStateOf(store.get(ModuleSettings.NATURAL_MODE)) }
    SmallTitle(text = "Zdjęcia")
    Card(modifier = cardModifier) {
        SettingSwitch(
            store = store,
            key = ModuleSettings.NATURAL_MODE,
            title = "Naturalny tryb zdjęcia",
            onChange = { natural = it },
        )
        AnimatedVisibility(visible = natural) {
            Column {
                SettingSwitch(
                    store = store,
                    key = ModuleSettings.NATURAL_NO_AI_DETAIL,
                    title = "Wyłącz wzmocnienie detali AI",
                    summary = "Tekst i faktury nie są przerysowywane przez sieć; wyłącza też wyostrzanie włosów",
                )
                SettingSwitch(
                    store = store,
                    key = ModuleSettings.NATURAL_NO_LCE,
                    title = "Wyłącz lokalne wzmocnienie kontrastu (LCE)",
                )
                SettingPercent(
                    store = store,
                    key = ModuleSettings.NATURAL_SOFTEN,
                    title = "Dodatkowe zmiękczenie",
                    summary = "Nie działa w trybie Master ani Ricoh",
                )
            }
        }
        SettingSwitch(
            store = store,
            key = ModuleSettings.UNLOCK_25MP,
            title = "Złagodź warunki automatycznego przełączania na 25 MP",
            summary = "Złagadza limity jasności, ISO, temperatury i ruchu. Wymaga opcji „Priorytet wysokiej rozdzielczości” w ustawieniach aparatu",
        )
    }
}
