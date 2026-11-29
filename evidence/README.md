# 证据索引

这里保存各次研究、构建、安装、用户反馈和发布的原始记录。文件名/日期说明记录阶段，不代表今天的状态；当前状态见[项目入口](../README.md)。可复用结论见[工程经验](../docs/engineering/engineering-lessons.md)，待续方案见[研究索引](../docs/research/README.md)。

## 关键入口

F-22未选8AAM的翼下吊舱：[原网格几何隔离资格](f22-unselected-pods-20261102.json)保存唯一LOD、刚性蒙皮、内外骨分区及腹舱Socket来源；[唯一机制与待验证范围](../docs/engineering/multi-sp-mount-design.md#f-22未选8aam的翼下吊舱修订源码候选)区分旧现场、静态解析和新源码候选，尚未编译或实机验证。

Double Trigger 合作模型问题的[EX02普通Su-57观察](double-trigger-ex02-su57-observation-20261101.json)及[原生弱引用接口核对](native-weak-entry-source-20261101.json)保存本轮来源与边界；源码候选的机制只在[挂载设计](../docs/engineering/multi-sp-mount-design.md#合作会话的首次弱身份修订源码候选)维护，尚未编译或实机验证。

三机候选作者实测及Su-47/YF-23撤除决定见[反馈与存档](three-bay-user-feedback-20261029.json)。

三机原生几何研究：[Su-47单架](su47-one-rack-static-20261029.json)、[TGM双LACM](su57tg-two-lacm-static-20261029.json)、[YF-23原生站位](yf23-native-stations-static-20261029.json)。

主页源码、原上传ZIP及文档快照差异见[20261024主页接收回执](pages-workflow-intake-20261024.json)；作者的2.25.2正式发布确认、本次生成材料与下载核对见[发布准备记录](2.25.2-publication-preparation.json)。发布顺序只维护在[新版发布流程](../docs/project/release-workflow.md)；本地准备不证明Cloudflare、蓝奏云或Nexus已由本工具上传。

| 主题 | 入口 | 回答的问题 |
|---|---|---|
| 2.28.0本地交付 | [EXE、ZIP与网页材料](2.28.0-delivery-20261129.json)／[作者反馈](2.28.0-user-acceptance-20261129.json) | 构建源码、作者原文、签名与包内核对；作者反馈测试没问题，未提供逐项范围；未确认上传 |
| 2.27.1 beta4模型与加载顺序 | [源码接收](2.27.1-beta4-source-integration.json)／[EXE与手工清单](2.27.1-beta4-exe-delivery.json) | 两批来源、完整构建、签名与58项资源/正文/PAK/安装器冻结核对；清单均待作者执行 |
| 2.27.1 beta3作者换装输入整合 | [源码快照接收](2.27.1-beta3-source-integration.json)／[EXE交付](2.27.1-beta3-exe-delivery.json) | 输入模块及136资源布局首次成套构建，签名/58项资源/脚本正文PAK核对；共享事件及锁定音仍待研究 |
| 苏霍伊布局与J-15T增量（20261104） | [源码接收](mod-layouts-j15t-source-intake-20261104.json) | 两项布局反馈及两套14组合，保留F-22附加资格；45机/46套/136资源静态核对，本轮不编译，原beta2包不含增量 |
| 2.27.1 beta2双批源码整合 | [源码接收](2.27.1-beta2-source-integration.json)／[EXE交付](2.27.1-beta2-exe-delivery.json) | 两批来源、44机/121资源同源合表及完整构建；58项资源、签名、正文/脚本/PAK回读，待实机验证 |
| Mod外挂机体首批离线草案（历史阶段） | [九机63项选位与Su-35SX固定EML](mod-external-layout-drafts-20261103.json) | 原包身份、真实Socket和炮体末键姿态；未完成挂架支撑/接触或运行接入，不是已安装模型 |
| Mod九机源码与派生资源 | [当前r5来源](mod-external-runtime-source-r5-20261104.json)、[静态接触r5](mod-external-geometry-review-r5-20261104.json)、[编译准备](mod-external-build-readiness-r5-20261104.json) | 九机63项组合、40份新增挂架和完整132资源输入；源码已接入，未编译、测试或安装。r1/r2保留历史布局；[r4](mod-external-runtime-source-r4-20261104.json)保留前次MKS数量分配；[r3来源](mod-external-runtime-source-r3-20261104.json)和[接触记录](mod-external-geometry-review-r3-20261104.json)保留未采用后腹借位，原因及当前方案统一见挂载设计 |
| J-15T双配装多SP模型 | [准确类/布局与资源](j15t-runtime-source-20261104.json)、[十四组合静态接触](j15t-geometry-review-20261104.json)、[编译准备](j15t-build-readiness-20261104.json) | 两套各七组合，第一套固定双EML，第二套按s06/s07/s09准确类区分；4份新静态架及完整136资源输入，未编译/测试/安装 |
| beta3模型现场反馈修订 | [诊断](mount-feedback-diagnosis-20261104.json)、[布局/资源](mount-feedback-runtime-source-20261104.json)、[21组合静态接触](mount-feedback-geometry-review-20261104.json)、[编译准备](mount-feedback-build-readiness-20261104.json) | J-15T第二套任务准入、EML禁机腹、Su-27M四XLAA与双枚LGPB轮转；完整139资源输入，修订未编译/测试/安装 |
| Mod下一批候选筛查 | [作者页与原包摘要](mod-next-batch-candidates-20261105.json) | 23入口中19个完整解析，十二组优先项目与条件/受限候选；只筛选，未生成最终七组合或改运行布局 |
| Mod第二批源码与资源 | [运行/资源来源](mod-next-runtime-source-20261105.json)、[329项静态记录](mod-next-geometry-review-20261105.json)、[编译准备](mod-next-build-readiness-20261105.json) | 十七组、195准确类、47套布局；新增61资源，完整200资源/400成员输入。炮舱与局部固定姿态已接线，未编译、测试或安装 |
| F-15 ACTIVE双SP回退 | [日志诊断](active-model-fallback-20261105.json) | beta4的MGP＋LAGM在内移架相对姿态回读检查失败；修订仅位置刷新、几何回读及失败补偿校验，未编译或实机验证 |
| Su-37U三SP模型回退 | [原日志分析](su37u-model-fallback-20261105.json)、[只读现场与限定契约](su37u-hgp-persistent-mesh-20261105.json) | HGP四个持久组件实际均为w_bullet_SM，原表要求HGP弹丸网格而拒绝；限定Su-37U登记准确占位网格/包别名，源码未编译或实机验证 |
| Su-30MKM带GPB避让吊舱 | [布局/资源](su30mkm-gpb-clearance-runtime-20261105.json)、[十四组合几何](su30mkm-gpb-clearance-geometry-20261105.json)、[Damocles专项](su30mkm-gpb-pod-clearance-20261105.json) | 复现旧SP18与吊舱接触；双挂8AAM4＋GPB2，三挂8AAM2＋HPAA2＋GPB2，完整保留吊舱并撤去机腹导弹架；该阶段202资源输入，未编译或实机验证 |
| 2026-11-06多机飞行反馈与Block III封存 | [布局/资源](mod-flight-feedback-runtime-20261106.json)、[84项组合](mod-flight-feedback-geometry-20261106.json)、[吊舱/离架/贴翼专项](mod-flight-feedback-specialized-20261106.json) | 十二准确配装38项混挂，固定QAAM/吊舱容积/离架通道及QAAM外置；ACTIVE原生分侧；六个Block III槽/11类停用保留。233资源/466成员，未编译 |
| F/A-18C特殊皮肤挂架去重 | [布局/资源](f18c-rack-review-runtime-20261106.json)、[十二项混挂专项](f18c-rack-review-geometry-20261106.json) | 三套特殊配装，八项变体调整；挂架面交及重复面分别核对，第12号三挂依作者选择保持UGB两枚。完整236资源/472成员，未编译 |
| J-15T第二套LASM beta6停留续查 | [现场/边界](j15t-lasm-followup-20261106.json)、[等位静态承载](j15t-static-lasm-runtime-20261106.json)、[七组合几何](j15t-static-lasm-geometry-20261106.json) | 原更新修订已安装；组件坐标跟随仍有屏幕停留反馈，三种混挂改借LAAM静态内侧双点，217资源保持，候选未编译 |
| 两套Su-25TM完整静态复核 | [布局/资源](su25tm-review-runtime-20261105.json)、[十四布局几何](su25tm-review-geometry-20261105.json)、[整舱/挂架/原生取位专项](su25tm-review-specialized-20261105.json) | TM1混挂四枚4AGM、完整火箭巢及最内侧UGB；TM2双挂八站，SFFS动态原因未确证。217资源/434成员，未编译 |
| F-15M扩容、F-CK-1C去油箱及F-8E撤除 | [布局/资源](mod-visual-feedback-runtime-20261105.json)、[35项静态几何](mod-visual-feedback-geometry-20261105.json)、[导轨/油箱专项](mod-visual-feedback-specialized-20261105.json) | HVAA仅后腹两枚并增加8AGM；混挂使用三份无油箱副本；F-8E不再准入或预加载。原202资源保持，完整211资源/422成员，源码未编译 |
| 2.27.1 beta1合作模型修订 | [源码接收](2.27.1-beta1-source-integration.json)／[EXE交付](2.27.1-beta1-exe-delivery.json) | 首次稳定身份、姿态原因与同实例故障保护；完整构建/签名、58项EXE资源、包内正文及头文件来源核对，待实机验收 |
| 2.27.0作者发布确认（20261101） | [发布确认与同步范围](2.27.0-publication-confirmation-20261101.json) | 作者确认已发布并授权推送main；同步交付清单，不提交发布包或重编，不冒充独立在线核验 |
| 2.27.0正式发布材料（20261031） | [作者正文及发布授权](2.27.0-release-preparation-20261031.json)／[EXE、ZIP与网页交付](2.27.0-release-delivery-20261031.json) | beta7转正式2.27.0、原字节接收两份中文并同步英文；完整构建、签名及包内同源核对，待作者上传后另核远端 |
| 2.27.0 beta7姿态去线与X-02S优化 | [EXE交付回执](2.27.0-beta7-exe-delivery.json)／[优化源码快照](x02s-eml-performance-intake-20261031.json) | 最新姿态及同实例切换优化已成套构建；签名/包内字节核对，20ms目标未实测 |
| 2.27.0 beta6姿态天地显示与X-02S EML构建 | [EXE交付回执](2.27.0-beta6-exe-delivery.json) | 姿态v3、固定倒T和旋转天地，首次构建X-02S EML常驻；签名、脚本、构建来源和更新日志核对，待实机验收 |
| beta5作者功能验收及X-02S EML源码接收 | [作者反馈](2.27.0-beta5-user-acceptance-20261031.json)／[未提交快照接收](x02s-eml-source-intake-20261031.json) | beta5功能正常；新增EML常驻源码未编译，不混同验收范围；来源字节和恢复路径保留 |
| 2.27.0 beta5加载误报修复与姿态修订 | [EXE交付回执](2.27.0-beta5-exe-delivery.json) | MiG-31提示归因、真实故障判断、姿态红色补偿/再放大及紧凑HUD；完整构建/签名，待实机验收 |
| 2.27.0 beta4视角/HUD/姿态与Double Trigger整合 | [EXE交付回执](2.27.0-beta4-exe-delivery.json) | 四项来源、完整构建、签名及包内更新日志核对；未安装或实机验收 |
| alpha2整合修订EXE与设计稿审核 | [构建与回读](2.26.2-alpha2-integrated-exe-20261028.json)／[设计稿批准范围](2.26.2-alpha2-design-intake-20261028.json) | XFA-36收尾、已接收模型及管理操作修订；92资源与双语正文核对，设计稿七项中文待逐条确认；未安装或实机验证 |
| 混装实机反馈与XFA-36 OSL | [作者反馈](real-conflict-user-feedback-20261028.json)／[OSL兼容研究](xfa36-osl-switch-20261028.json) | F-17V、Gleipnir、X-02R A/B、UI-4054三SP无报错；XFA-36出现TLS收尾错误，已接收限定修复源码，未编译或重新验收 |
| 真实冲突机体安装与恢复入口 | [20261028安装回执](real-conflict-aircraft-installed-20261028.json) | XFA-36A包/F-17V/Gleipnir共5份原PAK，补回5条真实目录至179条；保留X-02R/UI-4054并逐项复核6个不同内容成员。核心/UI与设计稿保持，未注入人工错误或启动游戏，退出后可一键恢复B组 |
| 最新研究接收、IEWS修正与中文设计稿 | [源码与审核稿回执](2.26.2-latest-source-and-management-review.json) | 接收1b56361/f59e81f，33机/231决策/92资源；Super Kai补充真实类IEWS显示。当前四分页和608条文字清单供审核，未编译/安装，不扩大旧验收 |
| 2.26.2 alpha2自测与开发故障EXE | [源码接收](2.26.2-alpha2-source-integration.json)／[两包交付核对](2.26.2-alpha2-exe-delivery.json)／[首次环境状态](2.26.2-alpha2-test-environment.json)／[快照完成与简化入口](2.26.2-alpha2-test-panel-ready.json) | 四机外挂、检查/隔离/恢复、常规包和默认关闭的开发注入；90资源、双语正文及签名已核对。游戏退出后已完成alpha1快照，入口简化为面板快速五轮；实机用例未执行 |
| alpha2快速验收与T6漏触发 | [作者反馈及定位](2.26.2-alpha2-quick-feedback-t6.json)／[修正版开发包](2.26.2-alpha2-t6-fix-delivery.json) | 作者确认快速1—3轮通过；第4轮T6已启用但未触发，事件注入漏覆盖轮询接入。已修正并独立出包，面板支持保留结果重测第4轮；待补测4—5轮，不追认严重保护通过 |
| alpha2作者验收及Super Kai名称核查 | [验收与来源](2.26.2-alpha2-user-validation.json) | 修正版4—5轮、四机多SP模型、三种炮类HUD亮度通过；视角待测。Super Kai官方名称IEWS，现行显示修正遗漏，效果不据名称判断 |
| MiG-21右侧MGP炮口火光 | [20261030只读现场](m21b-mgp-muzzle-20261030.json) | SWP1的sp11/sp12均挂同一机炮粒子；右侧限定显隐源码候选，未编译或实机验证 |
| MiG-21单MGP双发候选 | [现场、原生路径与两份资源](mgp-single-pod-20261028.json)、[前次画面观察](mgp-visual-observation-20261028.json) | 真实受控玩家、双空网格发射口、成对子弹；保Gunplay当时伤害/弹道与原生双路扣弹，仅合并取位；未编译或验证新单吊舱 |
| 本体/DLC外挂机体候选 | [四机来源与13份资源](remaining-external-mounts-20261028.json)、[实际编码cooked引用](remaining-external-mount-audit-20261028.json) | 原13资源阶段：A-10C/Super Kai、F-104C双SP及MiG-21bis的RKT＋SAAM；当时MGP退让，随后增量见上行单MGP记录；两机三SP继续原生退让 |

| F22单供位架七组合接线草案 | [20261028静态转换](f22-internal-mount-design-20261028.json) | 旧方案转换为唯一SWP3/局部租约格式，区分内部与侧弹；未注册运行，旧6/6/14池和30骨记录不冒充当前现场 |
| F22内舱混挂源码候选 | [20261029源码输入](f22-internal-runtime-source-20261029.json) | 原站位和已核侧部关闭姿态；源码候选未编译或实机验证 |
| F22内外弹位与侧舱请求 | [20261029静态核对](f22-requested-bay-behavior-20261029.json) | 原始候选的内外站位符合请求；侧舱独立控制及当前现场待核 |
| 普通Su-57完整内舱混挂源码候选 | [20261028同源方案与静态对照](pkfa-internal-mount-source-20261028.json) | 原28机/77资源不变；追加七组合、GPB静态供位与SWP1局部租约，模型关闭保既有行为；尚未编译/安装/实机通过 |
| 普通Su-57双4AAM现场反馈 | [20261028反馈与源码调整](pkfa-dual-4aam-feedback-20261028.json) | 双弹活动供位、旧会话门禁修正及连续性故障诊断；尚未编译或实机验证 |
| 普通Su-57关舱正常与两种显示状态操作 | [20261028只读记录](su57-bay-live-observation-20261028.json) | 作者确认无不闭合，两种状态均有成功切换日志；599次动态采样只覆盖开启状态末轮，不将数值回落认定可见故障，不改Su-57行为 |
| F35关闭模型的旧舱门输出残留 | [20261028只读现场](f35-bay-live-observation-20261028.json) | 实际2.26.2 alpha1，MSL下spwc已闭但swc1/swc2/swcc仍为1；精确身份、安装摘要和来源代码比较，不是修复候选已通过 |
| 官方内舱静态续研与F35候选 | [20261028方案与来源](internal-bay-static-plan-20261028.json) | 基于正式2.26.1；F35外观门禁缺口、共用收尾迁移及九机逐组合旧来源/新路线，未编译、测试、安装或实机验证 |
| 六个Mod机体入口用户验收 | [20261028作者功能反馈](mod-aircraft-user-acceptance-20261028.json) | X-02R A/B、J-20A/B/S和RH-172功能正常；不补造逐项测试或追认ZSD组合冲突已修复 |
| X-02R与三个J-20启用 | [20261028切换B组及摘要核对](x02r-j20-enabled-20261028.json) | 作者确认由A切B；四个Mod六份PAK及目录一致，作者页面与未知项登记，未实机验证 |
| 2.26.2 alpha1自测EXE | [构建、文档及RH-172核对](2.26.2-alpha1-exe-delivery.json) | 完整构建和签名核对；RH-172此前已安装且与原包一致，候选EXE和机库表现待作者实机验证 |
| 2.26.2 alpha1源码集成 | [四份来源与中文日志批复](2.26.2-alpha1-source-integration.json) | 三线程的VR5°、连续环绕、HUD炮类亮度及IEWS显示；来源字节/冻结摘要核对，未编译/测试/安装，不生成新EXE/ZIP |
| 2.26.1作者发布确认 | [20261025发布与main收尾](2.26.1-publication-confirmation-20261025.json) | 作者报告已发布；同步2.26.1清单及当前规则，不提交发布包，不追认本轮独立远端核验 |
| 2.26.1正式EXE与ZIP | [完整构建与交付](2.26.1-exe-delivery.json) | 作者最新中文原字节、四份英文全文重译、同源资源与签名；正式EXE/50成员ZIP，未安装/上传 |
| 2.26.1正文同步核对 | [实际EXE、ZIP及UI DLL回读](2.26.1-document-sync.json) | EXE安装器/部署正文16份、ZIP根正文8份、实际F6界面DLL中日志/授权4份均来自最新user，未执行入口 |
| 2.26.1网页上传包 | [完整Pages包与历史列表](2.26.1-pages-delivery.json) | 顶部2.26.1两条更新，历史最早至2.26.0含2.25.X；R2单入口、旧签名与28成员回读，远端/部署未核 |
| 2.26.1网页历史与R2词条 | [旧包核查及中文逐条批复](2.26.1-pages-history-source.json) | 旧包含2.25.X，线上读取受阻；历史升序至2.26.0、最新2.26.1及正文刷新，R2中文词条逐条获准 |
| 2.26.1四份英文全文重译 | [重新翻译与逐行对照](2.26.1-full-retranslation.json) | 作者要求送回收站后重译；当前中文原稿摘要不变，新英文逐行对应；此前翻译包不交付 |
| 2.26.1作者中文原稿与翻译 | [原字节接收与全局审核规则](2.26.1-author-text-intake.json) | 四份中文摘要、英文同步及中文逐条审核约束；重新制作正式EXE/ZIP/网页，暂停构建原现场保留 |
| 2.26.1正式验收与授权 | [作者反馈及正式版本确认](2.26.1-release-authorization.json) | CFA-44模型开关、EML与舱门、F-2A普通飞行及其他功能反馈；授权合main和重建正式EXE，不扩大为故障注入等专项通过 |
| 2.26.1 alpha3三线程集成EXE | [来源、构建与交付](2.26.1-alpha3-integration-delivery.json) | 原生英文标签、性能及兼容/CFA机腹舱三来源合并；核心/UI/EXE完整编译和签名核对，77资源154成员；未安装/实机验收，不替代正式2.26.0 |
| CFA EML持续掉帧研究 | [现场与动态对照](cfa44-eml-steady-performance-20261025.json) | alpha2同进程EML/ADMM只读采样、内存查询热点、取位连带炮口巡检的证据和限制；未实施修复，不把样本比例当FPS收益 |
| alpha2首轮性能反馈 | [用户观察与日志](2.26.1-alpha2-performance-feedback-20261025.json) | F-2A普通飞行和选装改善；CFA EML模型开启时持续掉帧待定位；不将FPS观察当完整帧剖析 |
| 2.26.1 alpha2性能自测EXE | [构建与交付核对](2.26.1-alpha2-runtime-performance-delivery.json) | main与F6精确来源、核心/UI完整编译、Lua语法/接口/保护摘要及作者签名；只交付EXE，未安装或实机验证 |
| 任务内与原生选装性能基线 | [20261025日志摘要](runtime-performance-baseline-20261025.json) | main与F6来源锚、alpha1进程样本及本机日志快照；不代表alpha2收益或受控A/B |
| 2.26.0验收与main收尾 | [20261025验收与文档接收](2.26.0-main-acceptance-20261025.json) | 作者确认安装包/Mod正常；三份手改TXT原字节接收，文字生成同步；仅授权推送main，不重编或重包，不改原产物/回执 |
| 2.26.0仅R2网页 | [交付与R2核对](2.26.0-pages-r2-only.json) | 停用蓝奏云、隐藏备用区；R2完整SHA256匹配修订2，完整中英文章节与历史签名保留，未部署或重编EXE |
| 2.26.0安装器主页修订2 | [来源与交付](2.26.0-installer-homepage-revision2.json) | 新版提示固定进主页，版本不变；冻结一致的游戏构建复用，C#重编并重签，独立修订目录交付与配套网页签名同步，未运行或上传 |
| 2.26.0网页交付 | [交付与核验边界](2.26.0-pages-delivery.json) | 指定网页线程成果、新蓝奏云链接、完整正式日志和22个成员；作者要求先制作，R2文件不一致尚未通过，未部署 |
| 2.26.0正式EXE与ZIP | [交付与Vortex静态核对](2.26.0-exe-delivery.json) | 作者最新中文原字节、对应英文、来源38f1255、完整构建与三用途签名；50成员ZIP、40项Vortex映射及四尺寸游戏图标核对。待作者上传与最终下载链接，不提前修改stable，release_notes完整使用2.26.0章节 |
| 2.26.0正式版本确认与日志 | [验收与版本确认](2.26.0-release-authorization.json) | 作者确认alpha5正常并指定2.26.0；汇总2.25系列主要变化、移除玩家alpha明细，保留历史记录；正式标识与双语文字已整理，尚未构建或上传 |
| 正式2.24.1 | [integration](2.24.1-integration.json)、[release](2.24.1-release.json)、[授权](2.24.1-release-authorization.json) | 当次来源、检查、发布成员与授权；不证明后续实际安装 |
| 2.24.2双语交付候选 | [交付核对](2.24.2-delivery.json) | 人工正文接收、双语词条、冻结构建、ZIP及EXE摘要和无安装预览；不代表游戏实测或已上传 |
| 2.24.3仅EXE交付候选 | [EXE交付核对](2.24.3-exe-delivery.json) | 新首页、F6及DLC许可调整的完整构建、封装来源、文件版本和EXE摘要；未运行安装器、测试或游戏，未单独交付ZIP |
| 2.25.0三线程整合候选 | [EXE交付核对](2.25.0-exe-delivery.json) | 三线程精确来源、完整核心/UI编译、18 Lua/21运行文件、内嵌ZIP原字节、DPI和EXE版本/摘要；未安装或游戏验收 |
| 2.25.1界面与候选漏机修订 | [EXE交付核对](2.25.1-exe-delivery.json) | 水印/反馈卡片、Patch分类依据及两入口共用判断、964507d接收、完整构建、内嵌ZIP和EXE版本/摘要；未安装或实机验收 |
| 2.25.2快速任务初始化修复 | [EXE交付核对](2.25.2-exe-delivery.json) | 辅助错误隔离、日志上方布局、完整构建/封装、版本和内嵌载荷摘要；未安装或游戏验收 |
| 2.25.3 alpha1自测候选 | [前阶段来源接收](2.25.3-alpha1-source-intake.json)、[最新EXE交付与测试清单](2.25.3-alpha1-exe-delivery.json) | 最新7e255e1、已包含cc924a5、完整构建与内嵌ZIP核对；人工正文、英文源更名及两种语言各四份说明。未安装或游戏验证，正式仍为2.25.2 |
| alpha1用户反馈与alpha2源码 | [反馈/修订](2.25.3-alpha1-feedback-alpha2-source.json) | 快速任务多SP、暂停时退格/空格优先修订；确认当前运行文件匹配alpha1，公共舱两机未生效且暂缓；alpha2未编译、测试或安装 |
| 2.25.3 alpha2自测EXE | [交付与待测项](2.25.3-alpha2-exe-delivery.json) | 快速任务多SP、F6键盘隔离修订的完整构建；21份运行载荷、48成员ZIP、八份说明、版本及保护摘要核对；未安装或游戏验证 |
| 2.25.3 alpha3自测EXE | [交付与待测项](2.25.3-alpha3-exe-delivery.json) | 接收皮肤功能并兼容alpha2多SP预设、修订补给说明报错；完整核心/UI构建、48成员ZIP、八份说明及EXE版本/摘要核对，未安装或游戏验证 |
| 2.24.2文字迁移复核 | [改动与静态检查](2.24.2-localization-review-20261024.json) | 原生选装/补给、通知、错误映射及封装的实际范围；既知翻译回归已修正，补齐Lua启动日志旧号残留；未编译/游戏验证 |
| 2.25.3 alpha4自测EXE | [交付与待测项](2.25.3-alpha4-exe-delivery.json) | 来源9ed9863，完整核心/UI构建，18份Lua、48成员ZIP、八份说明及EXE版本/摘要核对；核心日志版本和Lua旧号移除已静态核实，未安装或实机验证 |
| 2.25.3 alpha5保护与作者入口 | [交付与四项待测清单](2.25.3-alpha5-exe-delivery.json) | 接收6ce2881，作者确认alpha4基本实机通过；复用现有CNG密钥的公钥，三用途签名、DLL精简加载数据、50成员ZIP与双语说明核对；安装器/F6双语主页及咖啡入口同源。未运行安装器/测试或游戏，发行后运行期核验未接入 |
| alpha4补给预览/日志源码 | [定位与修订](2.25.3-alpha4-preview-log-source.json) | alpha3最新日志的同组件挂架记录误判、联合基线核对和VERSION构建注入；仅静态审阅，未编译/测试/安装，F6状态发布性能暂未处理 |
| alpha3皮肤与补给源码 | [来源/故障](2.25.3-alpha3-skin-resupply-source.json) | 皮肤功能此前未进alpha2，schema3保留两种旧多SP格式；补给排版的翻译多返回值根因和修订，构建/实机验证另记 |
| 2.24.3安装器DPI修订 | [DPI修订核对](2.24.3-dpi-exe-delivery.json) | 系统DPI清单、复用游戏载荷、EXE摘要及120 DPI双语页面离线预览；产物生成后用户要求停止后续编译，未安装或操作游戏 |
| 2.23.1验收/标识 | [用户验收](2.23.1-formal-user-validation.json)、[标识变换](2.23.1-formal-version-label.json) | 已测功能和正式标识的关系 |
| alpha1安装 | [预检](2.24.0-alpha1-install-preflight.json)、[完成](2.24.0-alpha1-install-completion.json) | 当时Vortex链接处置、个人资料与实际交换；不当作实时安装状态 |
| 更新模块 | [alpha1来源](2.24.0-alpha1-source-intake.json)、[alpha2来源](2.24.0-alpha2-source-intake.json) | UI、更新清单和通知的接收范围 |
| 快速任务入口研究 | [20261024只读观察](quick-mission-observation-20261024.json)、[原生入口依据](quick-mission-native-entry-20261024.json)、[2.25.0失败定位](quick-mission-failure-20261024.json)、[多SP/皮肤/PART静态依据](quick-loadout-options-source-20261024.json) | 23关实值与M6/DLC2手动出击观察；不证明自动启动或跳CG可用，原始日志及代码仅留本机Temp |
| 挂载完整原料 | [refresh](2.23.0-refresh-integration.json)、[Socket核对](mount-socket-reference-audit-20261021.json)、[TGM r2](f18etg-whole-rack-socket-r2.json) | 77资源阶段的来源及资格 |
| 原生/第三方边界 | [原生退让](special-aircraft-native-fallback-20261022.json)、[UAV/HPM契约](mod-special-sp-contract-20261022.json) | 哪些对象与使用路径可被放行 |
| Mod机体分组安装 | [20261023安装](aircraft-mod-profiles-installed-20261023.json) | 用户选择原作者资源分组启用、部署范围和缺项保留；不代表实机通过 |
| CFA-50与机库名称 | [20261023核对](cfa50-visibility-review-20261023.json) | 呼号包名称覆盖、用户授权禁用、CFA-50两包同字节及当前目录核对；显示仍待用户重启确认 |
| CFA-50检索与F6退格回归 | [20261024源码核对](f6-aircraft-input-source-20261024.json) | FA50/241候选仍在、正式名称解析及退格预读/原始键盘漏隔离；已安装UI与2.25.2交付摘要相符，旧修复已合入；新修订未编译或实测 |
| XFA-33独立替换组 | [20261023入库](fenrir-profile-installed-20261023.json) | 三型替换关系、与Su-35SX隔离、保持A组、CFA-50机库已找到的后续反馈；未启用或实机验证新组 |
| CFA-50的EML与十字键旧现场 | [20261023现场](cfa50-eml-runtime-review-20261023.json) | 当时的资源/姿态采样及十字键核对；后续用户确认机腹炮体存在，旧“炮体未展开”解释已在下条纠正，原回执保留 |
| CFA-50顶部舱门源码候选 | [20261024舱门](cfa50-bay-animation-source-20261024.json) | 用户更正机腹EML模型存在；2.25.2现场/作者分域/原生分派确认旧顶部域残留，新增限定源码收尾；未编译/测试/安装。记录当时其他Mod长按正常、CFA-50 ESM暂缓，后续恢复机制研究见下条；旧回执解释以本轮纠正为准 |
| CFA-50机体ECM与僚机ESM机制 | [20261024机制](cfa50-ecm-esm-mechanism-20261024.json) | 后续恢复研究：机体30秒干扰/3秒后处理、僚机20秒支持、原生长按姿态门禁；用户确认召唤后蓝区，未新增产品修复、编译或安装，未逐次排除历史异常 |
| Mod机体名称与IRCM同类核对 | [20261024共用修复](mod-aircraft-reference-and-ircm-audit-20261024.json) | 176条目录/126条Mod基础类静态核对，软类引用名称修复；S32原生激活/自然结束现场及限定IRCM混装源码候选，核心/Lua须成套；F-14IA继续隔离，未编译测试安装 |
| SU-57/DarkStar/XFA-33舱门分域 | [20261024静态比较](bay-domain-multi-aircraft-static-20261024.json) | CFA-50方法解释、84份资源消费者/轨道对照，区分共用0/1域与公共域；建议共用内核＋精确资源profile，未扩展实现或操作游戏 |
| CFA-44机腹独立舱源码修订 | [20261025来源](cfa44-belly-bay-source-20261025.json) | 用户最终规则、原版swc1机腹双骨/兵装引用与共用单路策略，撤出Light旧复制写入者；未编译、测试、安装或实机验证 |
| 多机舱门限定源码候选 | [20261024源码范围](bay-domain-multi-aircraft-source-20261024.json) | 六目标分为共用0/1域收尾和公共舱重建连续性，CFA-50共用内核、Dark唯一写入责任、固定热路径开销与失败清理；仅静态核对，未编译/测试/安装或性能实测 |
| Mod机体长按切换键 | [20261024静态研究](mod-aircraft-hold-switch-static-20261024.json) | CFA-50复用原生副油箱输入；两处模拟按下/松开会截断真实长按，通用保护方案与未核计时/效果边界；未改代码或游戏 |
| 长按切换键源码修复 | [20261024源码](mod-aircraft-hold-switch-fix-source-20261024.json) | 两处内部切换改走原生跳过长按初始化参数，保留真实输入；未编译/安装/实测。另记录用户关闭总开关后EML仍无动画/炮体，按指令暂缓 |
| 动画半成品 | [产品访问](sp-animation-product-access.json)、[早期动画](mount-expansion-animated.json) | 研究依据与尚未成立的运行条件 |
| 仓库整理 | [20261023治理回执](project-governance-20261023.json) | 删除的分支tip、封存工作树、快照及本轮核对范围 |
| 文档与旧产物归档 | [20261023归档回执](artifact-archive-20261023.json) | 文档路径映射、旧包和DLL归档位置、仍保留依赖及核对范围 |
| 本机资产整理 | [20261023资产清单](local-assets-20261023.json) | 原路径到实际路径、归类、逐项处置、核对范围和GitHub研究恢复锚 |

快速任务2.25.1进入任务后三SP失效的[日志依据与源码修复范围](quick-mission-trisp-failure-20261024.json)记录辅助异常、机体隔离和未编译边界。

## 按主题定位其余记录

| 文件名特征 | 大致内容 |
|---|---|
| 版本号＋integration/installed/release/user-validation | 当次整合、安装、发布、用户反馈。研究号可能重复或高于后来正式号，须结合Git锚 |
| cfa44-*、switch-* | CFA兵装残留、切换成本、队列、炮口、异常与观测边界 |
| f22-*、pwmki-*、crash-capture-*、aircraft-*-pause-* | 准备页生命周期、出击退出、取证与暂停换机 |
| static-*、native-*、mount-*、local-*、m31b-*、f18e*、f18etg-* | 挂载几何、资源配方、碰撞、Socket与用户布局反馈 |
| gun-salvo-*、mod-*、special-aircraft-* | 齐射、第三方机体/兵装与安全退让 |
| camera-*、tracking-*、target-*、ui-*、management-* | 输入、镜头、界面与配置变更依据 |
| compatibility-* | 某次本机兼容尝试，不能推广为产品通用兼容保证 |

在本目录按文件名或字段定向检索即可；不要求日常通读全部JSON。需要全量文件名时用 `rg --files --no-ignore evidence`。关键文档直接链接其依据，避免本索引再复制每个回执的长篇摘要。

## 保存规则

- 原有JSON和被引用的摘要不改写，不为目录整齐随意移动。新事实写对应新记录，纠正当前正文中的错误解释。
- 实验、离线检查、实际安装、用户验收是不同证据；失败/未覆盖字段不能省略成“全部通过”。
- 安装器0.1.0/0.2.0回执目前在codex/delivery-installation分支；原根目录本机兼容回执在Temp/preserved-local-20261023。它们尚未进入此main目录，不能伪造相对链接。
- 原始转储、截图素材、游戏资源、个人文件留本机受保护目录，不为补齐索引而提交或公开。

- [2.26.2 beta 安装包交付](2.26.2-beta-exe-delivery.json)：候选源码、包摘要与验证范围。
快速出击黄色提示：[20261029日志和候选](quick-mission-transition-notice-20261029.json)，弹窗原文尚未确认。

- [2.26.2 beta2 安装包交付](2.26.2-beta2-exe-delivery.json)：内舱整合来源、包摘要与验证边界。
普通Su-57切换后崩溃：[20261029初查](su57-switch-crash-20261029.json)，本次无异常栈，原因未确认。

F-22与普通Su-57用户反馈：[20261029反馈修订](internal-bay-feedback-20261029.json)、[F-22动画端点](f22-feedback-animation-endpoints-20261029.json)，均待编译与实机确认。

- [2.26.2 beta3 安装包交付](2.26.2-beta3-exe-delivery.json)：反馈修订来源、包摘要与验证边界。
F-22与普通Su-57支架回缩反馈：[20261029修订](internal-bay-retraction-feedback-20261029.json)，[F-22支架端点](f22-rack-retraction-endpoints-20261029.json)、[Su-57采样及端点](pkfa-rack-retraction-endpoints-20261029.json)；未编译或验证。

- [2.26.2 beta4 安装包交付](2.26.2-beta4-exe-delivery.json)：支架修订来源、未提交差异摘要、包摘要与验证边界。

- [2.26.2 beta5 安装包交付](2.26.2-beta5-exe-delivery.json)：队列修订来源、构建摘要与验证边界。

- [beta6源码整合](2.26.2-beta6-source-integration.json)：三线程增量、原始差异摘要和验证范围。

- [beta6 EXE交付](2.26.2-beta6-exe-delivery.json)：安装包摘要、完整构建和待验证范围。

- [beta7源码整合](2.26.2-beta7-source-integration.json)：启动文案修改及Mod兼容修订来源和边界。

- [beta7 EXE交付](2.26.2-beta7-exe-delivery.json)：安装包摘要、完整构建和待验证范围。

- [玩家正文英文同步](player-docs-english-sync-20261030.json)：作者中文原稿摘要、英文同步范围和交付边界。

- [2.27.0源码确认](2.27.0-source-confirmation-20261030.json)：作者验收反馈、正式版本及改为仅同步GitHub的范围；[先前出包授权](2.27.0-release-authorization.json)保留当时事实。

- [2.27.0 beta1源码整合](2.27.0-beta1-source-integration.json)：HUD及手柄开关来源、协议整合与验证边界。

- [2.27.0 beta1 EXE交付](2.27.0-beta1-exe-delivery.json)：签名安装包摘要与待验证范围。

- [2.27.0 beta2源码整合](2.27.0-beta2-source-integration.json)：姿态来源、同步的HUD和视角候选及验证边界。

- [2.27.0 beta2 EXE交付](2.27.0-beta2-exe-delivery.json)：姿态图候选安装包、签名摘要与验证边界。

- [2.27.0 beta3源码整合](2.27.0-beta3-source-integration.json)：姿态图SPEED查找修订及来源。

- [2.27.0 beta3 EXE交付](2.27.0-beta3-exe-delivery.json)：SPEED查找修订安装包摘要及验证边界。

- [2.27.1 beta5源码接收](2.27.1-beta5-source-integration.json)：七项模型反馈提交、F-22基线衔接、217资源与未决SFFS偏移。

- [2.27.1 beta5 EXE交付](2.27.1-beta5-exe-delivery.json)：完整编译与作者签名、58项实际EXE资源回读、217资源/434成员及同源正文核对；未安装或游戏验收，不新增测试清单。

- [2.27.1 beta6源码接收](2.27.1-beta6-source-integration.json)：任务内换机皮肤选择、同机换肤与换机子协议3；保留beta5模型、217资源及既有玩家正文。

- [2.27.1 beta6 EXE交付](2.27.1-beta6-exe-delivery.json)：换机皮肤子协议3完整构建、作者签名及58项实际内嵌资源核对；217资源保持beta5字节，动态行为待作者验收。

- [2.27.1 beta7源码接收](2.27.1-beta7-source-integration.json)：J-15T与多机飞行反馈、Block III封存、皮肤显示编号及来源中文批准；233资源/466成员，旧217资源原字节保持。

- [2.27.1 beta7首次构建停止](2.27.1-beta7-build-failure.json)：EXE超过旧发布签名单文件上限，首次产物不可交付并原位保留；仅release上限同步两端后在新目录重建。

- [2.27.1 beta7 EXE交付](2.27.1-beta7-exe-delivery.json)：r2完整构建、作者签名、Python及实际C#发布验签、58项EXE资源与466成员核对；原失败包保留，测试清单仅在聊天提供，未安装或游戏验收。

- [X-49 OSL与F/A-18C挂架去重接收](mod-f18c-x49-source-integration-20261106.json)：139d771及41ca991，236资源/472成员、八项挂架变体及主线保留项静态核对；未编译，版本及现有beta7包保持。

- [2.27.1 beta8 EXE 交付](2.27.1-beta8-exe-delivery.json)记录构建来源、作者签名及包内资源核对结果。
