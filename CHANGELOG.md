# Changelog

## [1.5.0](https://github.com/pslowak/vienna-transport-ha/compare/v1.4.1...v1.5.0) (2026-12-25)


### Features

* **card:** select a stop for new cards ([#304](https://github.com/pslowak/vienna-transport-ha/issues/304)) ([e18850f](https://github.com/pslowak/vienna-transport-ha/commit/e18850fd88eeede5912809bfc19027817dc6a81e))
* **card:** show traffic infos as chips ([#305](https://github.com/pslowak/vienna-transport-ha/issues/305)) ([795ff9e](https://github.com/pslowak/vienna-transport-ha/commit/795ff9e419aa0df183327431baa4393532ac6407))
* **card:** validate entity ([#303](https://github.com/pslowak/vienna-transport-ha/issues/303)) ([6089de4](https://github.com/pslowak/vienna-transport-ha/commit/6089de496bd9d3a475f6c8b8fb116e0b7a2e1ada))
* **card:** validate lines ([#292](https://github.com/pslowak/vienna-transport-ha/issues/292)) ([ee19d7f](https://github.com/pslowak/vienna-transport-ha/commit/ee19d7f61d595e2a80b560b8982b00df91871aa7))
* **card:** validate max_departures ([#287](https://github.com/pslowak/vienna-transport-ha/issues/287)) ([fde0d6a](https://github.com/pslowak/vienna-transport-ha/commit/fde0d6a49cd9bdd59ccc51c4bcdb69c722c41244))
* **card:** validate show_traffic_infos ([#294](https://github.com/pslowak/vienna-transport-ha/issues/294)) ([a93e562](https://github.com/pslowak/vienna-transport-ha/commit/a93e562fc9a6915f4cde4212a3273c859934a1c8))


### Bug Fixes

* **card:** keep new empty lines visible in the editor ([#291](https://github.com/pslowak/vienna-transport-ha/issues/291)) ([950923a](https://github.com/pslowak/vienna-transport-ha/commit/950923af7f5d8b75f80316654433b8690615ff6f))

## [1.4.1](https://github.com/pslowak/vienna-transport-ha/compare/v1.4.0...v1.4.1) (2026-11-29)


### Bug Fixes

* **release:** put integration files at the zip root ([#283](https://github.com/pslowak/vienna-transport-ha/issues/283)) ([b85f946](https://github.com/pslowak/vienna-transport-ha/commit/b85f946a360fb9c0d0d9065031913e7071477b5c))

## [1.4.0](https://github.com/pslowak/vienna-transport-ha/compare/v1.3.0...v1.4.0) (2026-11-29)


### Features

* **parser:** include API description for unknown message codes ([#277](https://github.com/pslowak/vienna-transport-ha/issues/277)) ([231f11d](https://github.com/pslowak/vienna-transport-ha/commit/231f11dd5b39ca4f626f54f9cb7bdf0886f60673))


### Bug Fixes

* **card:** fall back to English for missing translations ([#269](https://github.com/pslowak/vienna-transport-ha/issues/269)) ([abb7ed6](https://github.com/pslowak/vienna-transport-ha/commit/abb7ed6c065a2c487660d655bc8c73d16a7cb19c))
* **frontend:** version card resource URL ([#256](https://github.com/pslowak/vienna-transport-ha/issues/256)) ([45a357c](https://github.com/pslowak/vienna-transport-ha/commit/45a357c82bb6dad8b51b6a2c9c86e7fdece3519b))
* **sensor:** exclude departures from recorder ([#255](https://github.com/pslowak/vienna-transport-ha/issues/255)) ([1e395cc](https://github.com/pslowak/vienna-transport-ha/commit/1e395cc7e4bb65ffe8b8a8b9c59c3cf4777616f8))
* **setup-flow:** rename package so Home Assistant doesn't call it as setup ([#278](https://github.com/pslowak/vienna-transport-ha/issues/278)) ([c122aad](https://github.com/pslowak/vienna-transport-ha/commit/c122aad1f0bc870ac36aa5b73fc87e9fa3f3f4ae))
* **setup:** stop binding the shared coordinator to the first config entry ([#282](https://github.com/pslowak/vienna-transport-ha/issues/282)) ([adfda84](https://github.com/pslowak/vienna-transport-ha/commit/adfda84619fe65c2379ca94e98c8f2dcf2006fe9))

## [1.3.0](https://github.com/pslowak/vienna-transport-ha/compare/v1.2.0...v1.3.0) (2026-11-21)


### Features

* **backend:** add stop list queries ([#243](https://github.com/pslowak/vienna-transport-ha/issues/243)) ([76391c4](https://github.com/pslowak/vienna-transport-ha/commit/76391c41c0b81f429d1c34b3a0e44262f0d0464d))
* **card:** add toggle to show traffic infos ([#201](https://github.com/pslowak/vienna-transport-ha/issues/201)) ([e5cce35](https://github.com/pslowak/vienna-transport-ha/commit/e5cce35cfdece64a6bc9bad0482ee3086d501b75))
* **config-flow:** pick stops by line during setup ([#247](https://github.com/pslowak/vienna-transport-ha/issues/247)) ([aaa0f84](https://github.com/pslowak/vienna-transport-ha/commit/aaa0f845870fd51c04decd9f94bcc36ab0409d15))
* **loader:** add stop list loader ([#242](https://github.com/pslowak/vienna-transport-ha/issues/242)) ([11f64ff](https://github.com/pslowak/vienna-transport-ha/commit/11f64ff080eb1584576a10b41139587a83422cd9))
* **scripts:** add script to build stop list from Wiener Linien open data ([e3a6116](https://github.com/pslowak/vienna-transport-ha/commit/e3a61161e765286acce3b4f48db3e8372342cbab))


### Bug Fixes

* **parser:** fall back to line when departure vehicle is missing ([#229](https://github.com/pslowak/vienna-transport-ha/issues/229)) ([7af6585](https://github.com/pslowak/vienna-transport-ha/commit/7af65852fb24445de7e636a98bb7396cec3ff808))

## [1.2.0](https://github.com/pslowak/vienna-transport-ha/compare/v1.1.2...v1.2.0) (2026-10-27)


### Features

* **backend:** add elevator disrutption infos to sensor ([#165](https://github.com/pslowak/vienna-transport-ha/issues/165)) ([5821a79](https://github.com/pslowak/vienna-transport-ha/commit/5821a79eee62ea21bad1a70e9e599fd7f2260569))
* **card:** display elevator infos ([#183](https://github.com/pslowak/vienna-transport-ha/issues/183)) ([71d6d02](https://github.com/pslowak/vienna-transport-ha/commit/71d6d02e562ca639f7d682a58210970591eff714))
* **card:** replace gray panels with a flat divided list ([#175](https://github.com/pslowak/vienna-transport-ha/issues/175)) ([e5cc1c9](https://github.com/pslowak/vienna-transport-ha/commit/e5cc1c991137db018e24c14349cae8867fd92668))
* **parser:** handle all Wiener Linien message codes ([#152](https://github.com/pslowak/vienna-transport-ha/issues/152)) ([ae26bc4](https://github.com/pslowak/vienna-transport-ha/commit/ae26bc4773abda838feeadc31d048e1d571b45e2))


### Bug Fixes

* **card:** drop departed rows after grace window ([#191](https://github.com/pslowak/vienna-transport-ha/issues/191)) ([79203ce](https://github.com/pslowak/vienna-transport-ha/commit/79203ce7414b8d1ae0e0719b839d4aefa2766cc5))
* **card:** keep departure countdown fresh while visible ([#190](https://github.com/pslowak/vienna-transport-ha/issues/190)) ([a15d1a8](https://github.com/pslowak/vienna-transport-ha/commit/a15d1a8374543759059edd5ced182ef3638047c1))
* **config-flow:** report which stop IDs are invalid ([#164](https://github.com/pslowak/vienna-transport-ha/issues/164)) ([5e0d2e7](https://github.com/pslowak/vienna-transport-ha/commit/5e0d2e7b6eabda73db652efe09bf9f3c210368b9))

## [1.1.2](https://github.com/pslowak/vienna-transport-ha/compare/v1.1.1...v1.1.2) (2026-10-02)


### Bug Fixes

* **card:** add prefix to card type ([#140](https://github.com/pslowak/vienna-transport-ha/issues/140)) ([ad7350f](https://github.com/pslowak/vienna-transport-ha/commit/ad7350fb842b0a990ad48d0b78a0ece6f2862706))
* **card:** prevent crash on missing metro lines ([#151](https://github.com/pslowak/vienna-transport-ha/issues/151)) ([64d5ec1](https://github.com/pslowak/vienna-transport-ha/commit/64d5ec13537b1a1ef21afbcad6c3951480467b95))
* **docs:** correct ARCHITECTURE.md path in copilot instructions ([#112](https://github.com/pslowak/vienna-transport-ha/issues/112)) ([f56e4ee](https://github.com/pslowak/vienna-transport-ha/commit/f56e4eeabdb54bb225a51ab3d4f0e7a84da59ef6))
* **editor:** add prefix to card type ([#143](https://github.com/pslowak/vienna-transport-ha/issues/143)) ([de641b0](https://github.com/pslowak/vienna-transport-ha/commit/de641b0bdb668fdefe3f127ba7f2e8553894fd48))
* **parser:** catch `AttributeError` on malformed API responses ([#126](https://github.com/pslowak/vienna-transport-ha/issues/126)) ([320d461](https://github.com/pslowak/vienna-transport-ha/commit/320d46117639f6c27c979382a773cdc989e75386))

## [1.1.1](https://github.com/pslowak/vienna-transport-ha/compare/v1.1.0...v1.1.1) (2026-09-09)


### Bug Fixes

* align Ruff target version with project's Python version ([#72](https://github.com/pslowak/vienna-transport-ha/issues/72)) ([8824764](https://github.com/pslowak/vienna-transport-ha/commit/88247649face6a079b2c3761a25792a5c65763fc))
* **client:** handle all transport and JSON errors as ClientError ([#94](https://github.com/pslowak/vienna-transport-ha/issues/94)) ([d9a6793](https://github.com/pslowak/vienna-transport-ha/commit/d9a6793109e71aecd8b53fb8791d577c6e938381))
* **config-flow:** reject unknown stop IDs ([#95](https://github.com/pslowak/vienna-transport-ha/issues/95)) ([ce6603d](https://github.com/pslowak/vienna-transport-ha/commit/ce6603d6dd0e5097bf4665998a4c571ea57da564))
* **config-flow:** surface connection and API errors during setup ([#70](https://github.com/pslowak/vienna-transport-ha/issues/70)) ([c9e4c31](https://github.com/pslowak/vienna-transport-ha/commit/c9e4c3140bde41235f74b49964bc66f88a94bfce))
* **hacs:** align minimum Home Assistant version to 2026.6.4 ([#110](https://github.com/pslowak/vienna-transport-ha/issues/110)) ([011a2b1](https://github.com/pslowak/vienna-transport-ha/commit/011a2b1e6d7306c33098ec78885913e098f87c60))
* **sensor:** serialize departure datetime as ISO string in state attributes ([#71](https://github.com/pslowak/vienna-transport-ha/issues/71)) ([1a8bc60](https://github.com/pslowak/vienna-transport-ha/commit/1a8bc60bf9d3d9f1e7958fb46156067e51b703a4))
* share single coordinator across all config entries ([#65](https://github.com/pslowak/vienna-transport-ha/issues/65)) ([e0b7456](https://github.com/pslowak/vienna-transport-ha/commit/e0b7456ac0d6e0ea60f1577c6acb553d3b28c410))

## [1.1.0](https://github.com/pslowak/vienna-transport-ha/compare/v1.0.0...v1.1.0) (2026-08-13)


### Features

* add HACS support ([#59](https://github.com/pslowak/vienna-transport-ha/issues/59)) ([3c1b3cc](https://github.com/pslowak/vienna-transport-ha/commit/3c1b3ccc38e3cf5f46db25cbbc88256a934e09c2))

## 1.0.0 (2026-08-07)


### Features

* add editor card ([#9](https://github.com/pslowak/vienna-transport-ha/issues/9)) ([c866a8a](https://github.com/pslowak/vienna-transport-ha/commit/c866a8af2c9f40b89ab0d13fcaf7440998fe8cc5))
* add format check in ci ([#13](https://github.com/pslowak/vienna-transport-ha/issues/13)) ([d8958dd](https://github.com/pslowak/vienna-transport-ha/commit/d8958ddfc878785b6bc4bc60124090bc4bf75b40))
* add line colors for departures ([#4](https://github.com/pslowak/vienna-transport-ha/issues/4)) ([a00b91d](https://github.com/pslowak/vienna-transport-ha/commit/a00b91dc19053e378781a9964231fd5002bf549d))
* add line filtering ([#1](https://github.com/pslowak/vienna-transport-ha/issues/1)) ([1edcc19](https://github.com/pslowak/vienna-transport-ha/commit/1edcc190278e44757e5c70919ab716ecdac30892))
* add option to limit shown departures ([#2](https://github.com/pslowak/vienna-transport-ha/issues/2)) ([55deb31](https://github.com/pslowak/vienna-transport-ha/commit/55deb31e01c497b2ada9bce817409b26df9013d5))
* add translation support for card and editor ([#11](https://github.com/pslowak/vienna-transport-ha/issues/11)) ([940665a](https://github.com/pslowak/vienna-transport-ha/commit/940665ae8f7ecd098105db765bf5db53a977c00d))
* **card:** add `getStubConfig` for card default values ([#46](https://github.com/pslowak/vienna-transport-ha/issues/46)) ([337069e](https://github.com/pslowak/vienna-transport-ha/commit/337069eb6969f88b314c1418c00c1f5a66f35e7a))
* **card:** display "now" for arriving vehicles ([#22](https://github.com/pslowak/vienna-transport-ha/issues/22)) ([16ae788](https://github.com/pslowak/vienna-transport-ha/commit/16ae78833f9f56216e611a088759885f4c5bb406))
* **card:** display card in card picker ([#45](https://github.com/pslowak/vienna-transport-ha/issues/45)) ([ae524db](https://github.com/pslowak/vienna-transport-ha/commit/ae524db8a6d47f2d43991679654d920e7cdf60af))
* **card:** show cooling indicator for air-conditioned vehicles ([#24](https://github.com/pslowak/vienna-transport-ha/issues/24)) ([d49162f](https://github.com/pslowak/vienna-transport-ha/commit/d49162fa1559eb4190e0c6e41f58fdcbd75b21a8))
* **coordinator:** use expiring cache as fallback on errors ([#33](https://github.com/pslowak/vienna-transport-ha/issues/33)) ([8b62185](https://github.com/pslowak/vienna-transport-ha/commit/8b621859a6a7003e4e075c2d3b777d471598d40b))
* **frontend:** auto-register Lovelace card when integration is set up ([#43](https://github.com/pslowak/vienna-transport-ha/issues/43)) ([ce9fe44](https://github.com/pslowak/vienna-transport-ha/commit/ce9fe4448a1c51ccd95629d5f752737f9d250200))
* handle API rate limit ([#6](https://github.com/pslowak/vienna-transport-ha/issues/6)) ([e0d1f79](https://github.com/pslowak/vienna-transport-ha/commit/e0d1f79337d3068c27d59426d7b1c8796f073171))
* introduce backend integration and connect frontend card ([#16](https://github.com/pslowak/vienna-transport-ha/issues/16)) ([9a40fb0](https://github.com/pslowak/vienna-transport-ha/commit/9a40fb03c8de16556d24f20d2d02a8da5914def7))
* make lines optional ([#3](https://github.com/pslowak/vienna-transport-ha/issues/3)) ([caf8d50](https://github.com/pslowak/vienna-transport-ha/commit/caf8d508147b19907142a1d3c096c0a7f363fc3f))
* **parser:** include information whether vehicle is cooled ([#23](https://github.com/pslowak/vienna-transport-ha/issues/23)) ([b682d46](https://github.com/pslowak/vienna-transport-ha/commit/b682d46ab5a9563f84863e948012776cddabaeba))


### Bug Fixes

* **card:** exclude public directory from library builds ([#42](https://github.com/pslowak/vienna-transport-ha/issues/42)) ([9a3c59d](https://github.com/pslowak/vienna-transport-ha/commit/9a3c59d08c5b4ff86ea5db6e962424bdd9a53a10))
* **config-flow:** update data description to match text selector ([#20](https://github.com/pslowak/vienna-transport-ha/issues/20)) ([2ca500c](https://github.com/pslowak/vienna-transport-ha/commit/2ca500cdd2acebbf37a72dce0cb88a0e25b427c6))
* exclude `manifest.json` from prettier ([#57](https://github.com/pslowak/vienna-transport-ha/issues/57)) ([9a900c6](https://github.com/pslowak/vienna-transport-ha/commit/9a900c638e1088da5d1d2883266e71ebe05552bb))
* **frontend:** handle duplicate static path registration ([#44](https://github.com/pslowak/vienna-transport-ha/issues/44)) ([0aa6920](https://github.com/pslowak/vienna-transport-ha/commit/0aa6920603edc09d51b5381f6086f6dbaa419b2e))
* **parser:** fall back to `time_planned` if `time_real` is not supported ([#17](https://github.com/pslowak/vienna-transport-ha/issues/17)) ([b3d4cc1](https://github.com/pslowak/vienna-transport-ha/commit/b3d4cc1ddeb191886cf8763a70daee329393abb1))
* **parser:** use `timePlanned` if `timeReal` is not available and vice versa ([#19](https://github.com/pslowak/vienna-transport-ha/issues/19)) ([c51974a](https://github.com/pslowak/vienna-transport-ha/commit/c51974acc56aefa729307fe7a54b0479702f4e38))
* rename package to match domain name ([#18](https://github.com/pslowak/vienna-transport-ha/issues/18)) ([f03bbb3](https://github.com/pslowak/vienna-transport-ha/commit/f03bbb3c17d384e87d97ba9aad112b31ac9dca7f))
* use vehicle type from line if available ([#15](https://github.com/pslowak/vienna-transport-ha/issues/15)) ([c0f97f9](https://github.com/pslowak/vienna-transport-ha/commit/c0f97f97a6ede67316ae7f348756e063daf74882))
