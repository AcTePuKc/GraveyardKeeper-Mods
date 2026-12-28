# Graveyard Keeper — българска локализация

**Български** · [English](README.md)

Неофициален български превод на първата игра Graveyard Keeper. За [Graveyard Keeper 2](https://github.com/AcTePuKc/GraveyardKeeper2-Mods) използвайте отделния проект.

Първата публична бета (0.1.0) включва 10 124 преведени записа от оригиналния английски езиков ресурс и съдържащите се в него DLC текстове. Преводът е направен с контекстуална редакция, съпоставка с официалните езикови версии и автоматизирани структурни проверки. Извършени са първоначални игрови тестове; пълната проверка на всички сцени, предмети и диалози продължава.

**Изтегляне:** [Nexus Mods](https://www.nexusmods.com/graveyardkeeper/mods/237) · [GitHub Releases](https://github.com/AcTePuKc/GraveyardKeeper-Mods/releases)

## Изисквания и инсталация за Windows

- Оригиналната игра Graveyard Keeper (проверена Steam версия с build ID 26588610; Unity Mono, **32-битова / x86**).
- Препоръчваме [Graveyard Keeper BepInEx 5 Pack](https://www.nexusmods.com/graveyardkeeper/mods/79), **5.4.23.6 за Windows x86**. По-ранната версия 5.4.21.0 x86 също е работила при разработката.
- През ноември 2026 г. играта отново преминава от x64 към x86. Ако модовете не зареждат, проверете архитектурата на `winhttp.dll` и журнала `BepInEx/LogOutput.log`. [Отделният фикс за ноемврийското обновяване](https://www.nexusmods.com/graveyardkeeper/mods/215) е предназначен за несъвместим зареждащ модул на BepInEx 5.4.23.5. Не е необходим при работещ x86 BepInEx.
- BepInEx не е включен в архива. Затворете играта, инсталирайте правилния пакет, ако е нужно, и разархивирайте българската локализация в основната папка на играта. Стартирайте играта и изберете **Български** от настройките.

Вижте [пълните инструкции за инсталиране и премахване](release/README-BASE-BG.txt).

## Основен превод

Българските текстове са във файла `localization/bg/labels.txt`, а версията и SHA-256 са записани в `localization/bg/metadata.json`. Това е редактираният български превод, а не оригиналният езиков ресурс.

В репозиторито се съхраняват само нашият код, документацията и одобрените български преводи. Оригиналните игрови ресурси, чуждите DLL-и, черновите, извлечените файлове и междинните компилации остават извън публичното репозитори.

За компилиране посочете инсталираната игра чрез `GameDir` и абсолютния път към файла с превода чрез `TranslationLabelsPath`.

## Преводи на допълнителни модове

[**Пълен каталог на българските преводи на модове**](mods/README.md)

Подготвени са 40 български езикови файла за 39 мода и алтернативния GYK Configuration Manager, общо 1 186 текста. Всички 39 публикувани мода (1 160 текста) са сверени с точните им английски ресурси и българските им JSON-и са заредени при контролирани тестове в главното меню и F1. За GYK Configuration Manager (26 текста) преводът е проверен спрямо изходния код, но все още не е открит официален компилиран архив за игрови тест. Пълната проверка в играта остава в ход. 21 избрани мода са активни в обичайния тестов профил; останалите 18 бяха проверени на отделни партиди.

Временният пакет [Optional Mods Preview 0.1.0](https://github.com/AcTePuKc/GraveyardKeeper-Mods/releases/tag/optional-mods-v0.1.0) събира 39-те проверени превода в едно изтегляне (и в [Nexus → Optional files](https://www.nexusmods.com/graveyardkeeper/mods/237?tab=files)). Инсталаторът пропуска липсващи и несъвместими модове и пази наличните преводи. Всичките 40 български JSON файла са предложени за включване в оригиналните модове чрез [Pull Request №1](https://github.com/p1xel8ted/Graveyard-Keeper-Mods/pull/1), без промени в кода. Предложението още очаква преглед. Преводите и общият незадължителен пакет остават достъпни тук; когато даден оригинален мод получи български език в официална версия, отделният превод за него вече не е необходим. Основният превод работи самостоятелно и **не включва чужди модове**.

### Препоръчани незадължителни модове

Използвайте само модовете, чиито функции желаете. Линковете водят към оригиналните им страници; проверете версиите и зависимостите им, преди да ги инсталирате.

| Група | Модове |
|---|---|
| Поправки и интерфейс | [Rest In Patches](https://www.nexusmods.com/graveyardkeeper/mods/125), [Misc. Bits and Bobs](https://www.nexusmods.com/graveyardkeeper/mods/55), [No Intros](https://www.nexusmods.com/graveyardkeeper/mods/47), [Save Now](https://www.nexusmods.com/graveyardkeeper/mods/41) |
| Придвижване, време и енергия | [Beam Me Up Gerry](https://www.nexusmods.com/graveyardkeeper/mods/61), [Longer Days](https://www.nexusmods.com/graveyardkeeper/mods/53), [Exhaust-less](https://www.nexusmods.com/graveyardkeeper/mods/42) |
| Инвентар, плячка и търговия | [Where's Ma Storage](https://www.nexusmods.com/graveyardkeeper/mods/62), [Auto-Loot Heavies](https://www.nexusmods.com/graveyardkeeper/mods/51), [Gerry's Junk Trunk](https://www.nexusmods.com/graveyardkeeper/mods/64), [Economy Reloaded](https://www.nexusmods.com/graveyardkeeper/mods/67) |
| Изработка и ресурси | [FasterCraft Reloaded](https://www.nexusmods.com/graveyardkeeper/mods/65), [Give Me Moar](https://www.nexusmods.com/graveyardkeeper/mods/70), [The Seed Equalizer](https://www.nexusmods.com/graveyardkeeper/mods/58), [No Time For Fishing](https://www.nexusmods.com/graveyardkeeper/mods/44), [Where's Ma Points](https://www.nexusmods.com/graveyardkeeper/mods/71), [Queue Everything](https://www.nexusmods.com/graveyardkeeper/mods/57), [Max Buttons Redux](https://www.nexusmods.com/graveyardkeeper/mods/59) |
| Църква и морга | [Pray The Day Away](https://www.nexusmods.com/graveyardkeeper/mods/72), [Bring Out Yer Dead](https://www.nexusmods.com/graveyardkeeper/mods/73) |
| Напомняния | [Thoughtful Reminders](https://www.nexusmods.com/graveyardkeeper/mods/52) |

За остарелите модове и заместителите им вижте секцията [Outdated / Consolidated в каталога](mods/README.md). Rest In Patches обединява основните функции на Fix Player Judder и Footprint Performance. Misc. Bits and Bobs предлага постоянно повишена скорост на придвижване, но не е идентичен със SprintOn, който добавя спринт с клавиш и разход на енергия. Работещият стандартен Configuration Manager остава поддържан.

За разработчици: [пакетиране и публикуване](release/README.md) и [списък за проверка на Nexus](release/NEXUS-CHECKLIST-BG.md).

## Лиценз

Нашият оригинален код и документацията към него са под [MIT](LICENSE). Българските текстови приноси са под [CC BY 4.0](LICENSE-TRANSLATIONS.md). Българските приноси във файловете за допълнителните модове могат да бъдат интегрирани и под GPL-3.0-only, съгласно лиценза за преводите. Оригиналната игра, DLC, чуждите модове и всички материали на трети страни запазват съответните си права и лицензи.
