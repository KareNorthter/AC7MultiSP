# 本机资产索引

这里供AI和开发者查原料、历史现场及恢复位置。玩家文档仍在docs/user/。本机主根为`E:/AC7_MultiSP`；下文相对路径从该根开始。GitHub保存源码和索引，不包含这些被忽略的大文件。

其他 AC7 Mod 的原包分类、快捷入口及暂留原位的原因统一见[其他 Mod 管理](other-mod-library.md)；项目自身冻结原料仍按本页定位。

X-49 OSL切换故障的原始日志副本、PID 3584暂停现场、原生契约只读采样和PAK提供者清单位于`E:/AC7_MultiSP/Temp/tasks/20261106-x49-osl/`，不入Git；结论及验收边界见[兼容性续研](../research/mod-aircraft-compatibility.md#x-49-osl切换失败2026-11-06)。

F/A-18C挂架去重的当前完整输入位于来源工作树`C:/Users/83717/.codex/worktrees/mod-external-multi-sp/AC7_MultiSP/Temp/tasks/20261106-f18c-rack-review/resources-r2/source/`，含236资源/472成员；同级`input-manifest.json`登记摘要，`runtime-r2.json`和`geometry-r2.json`对应Git两份专项证据，`views-r2/`和`all-combinations-r2.json`保留三套七组合投影/接触记录。`baseline-630c54b.hpp`为233资源基线，可交给准备器重放；`survey.py`和`fit.py`保留定位及UGB扩容冲突依据。`resources-r1/`、`runtime-r1.json`、`views-r1/`等是未采用的1＋1＋4临时候选，作者选择不改弹数后已撤出，不用于构建。旧233资源完整保持。机制与边界仅在[挂架去重](../engineering/multi-sp-mount-design.md#fa-18c特殊皮肤挂架去重2026-11-06未编译)维护。

2026-11-06多机飞行反馈阶段的完整输入位于本工作树`Temp/tasks/20261106-mod-feedback/resources-r5/source/`，含233资源/466成员，同级`input-manifest.json`登记摘要。`runtime-r5.json`、`geometry-r5.json`、`specialized-r5.json`对应当前Git三份证据，`geometry-r5/`为十二套配装三视图。`resources-r1/`的231资源、`resources-r2/`和`resources-r4/`的232资源及早期记录均原位保留；ACTIVE整体上移或加高未被当前方案采用。`active-whole-translation-rejected.py`、`active-height-extension-rejected.py`及`active-height-parser.patch`保留未采用的实现和解析器差异，连同r4派生原料，须今后作者明确恢复复杂改动后再整体复核，不可作为当前输入。`baseline-3e2388b.hpp`是217资源生成表，准备器可用`--baseline-header`显式读取。固定组件、支撑与借位核查脚本及只读原料均在任务目录中；未删除原包或旧输入。Block III封存和本轮机制仅在[飞行反馈续修](../engineering/multi-sp-mount-design.md#2026-11-06飞行反馈续修未编译)维护。

Su-25TM复核阶段的完整输入位于本工作树`Temp/tasks/20261105-su25tm-review/resources-r1/source/`，含217资源/434成员，同级`input-manifest.json`登记摘要；六份新资源的完整回读原料在同级子目录。`runtime-r3.json`、`geometry-r4.json`及`specialized-r3.json`对应当前Git内三个复核记录，`geometry-r4/`为三视图；布局和资源字节与r1相同，r2补齐UGB原BodySetup保持依据，r3统一新记录为UTF-8/LF。早期`geometry-r1/`和记录原位保留，因误把未改Socket算作新增挂点，其UGB机身接触报告不作为结论。`logs/manifest.json`登记本次只读磁盘日志快照；日志无离架坐标，`8996c0.txt`、`89d410.txt`为既有原生代码快照的离线反汇编摘录，原始快照和摘要见专项证据。准备器可用`--baseline-header`读取从a2c0d23恢复到Temp的211资源生成表。SFFS动态未结案及继续条件只在[挂载设计](../engineering/multi-sp-mount-design.md#su-25tm1tm2完整复核2026-11-05源码候选未编译)维护。

三机外观反馈阶段的完整输入位于本工作树`Temp/tasks/20261105-mod-visual-feedback/resources-r2/source/`，含211资源/422成员，同级`input-manifest.json`登记摘要；9份新挂架的配方、完整LOD/编码/cooked回读副本也在`resources-r2/`。`runtime-r2.json`、`geometry-r2.json`、`specialized-r3.json`分别保留最终布局、35项几何及油箱/闲置导轨专项记录，`geometry-r2/`有五套生效配装三视图。`resources-r1/`的205资源及早期几何、专项r1/r2原位保留：当时尚未核对闲置导轨与其他导弹的接触，不能当当前输入。准备器可用`--baseline-header`读取从ba70cee恢复到Temp的202资源生成表；机制和撤除F-8E后的边界只在[挂载设计](../engineering/multi-sp-mount-design.md#f-15mf-ck-1c及f-8e反馈2026-11-05源码候选未编译)维护。

Su-30MKM带GPB避让Damocles的本机副本位于本工作树`Temp/tasks/20261105-su30mkm-gpb-clearance/`。`resources-r1/source/`是MKM阶段完整202资源/404成员输入，同级`input-manifest.json`逐成员登记摘要；两份新挂架的配方、全LOD及编码/cooked回读副本也在该目录。`runtime-r1.json`、`geometry-r1.json`、`pod-clearance-r1.json`保留来源记录，`geometry-r1/`为含完整Damocles的三视图。准备器可用`--baseline-header`读取从ff1432f恢复到Temp的原200资源生成表；原200资源仍在下方第二批r3输入中。唯一机制及边界见[挂载设计](../engineering/multi-sp-mount-design.md#su-30mkm带gpb避让damocles2026-11-05源码候选未编译)。

ACTIVE模型回退的beta4磁盘日志快照位于本工作树`Temp/tasks/20261105-active-model-fallback/initial/`，`manifest.json`记录13份日志、版本及安装回执的来源、时间和SHA256。PID28916的MGP＋LAGM请求137及回退点见[诊断](../../evidence/active-model-fallback-20261105.json)；本次未读进程内存、调用游戏函数或修改安装目录。

Su-37U直接回退的beta4日志快照位于本工作树`Temp/tasks/20261105-su37u-model-fallback/initial/`，`manifest.json`登记12份日志/版本文件及摘要；同一PID28916请求152在SWP2/HGP的sp21失败，原阶段见[日志分析](../../evidence/su37u-model-fallback-20261105.json)。作者随后暂停任务，`su37u-flight-paused-r1.json`保存基础类玩家、4/4/6模型池及四个HGP占位网格，采集脚本仅申请0x410权限；后续离开原机后采集未取得HGP默认对象，`hgp-defaults-r3.json`为空结果，不伪称取得CDO。原始蓝图JSON沿用下方第二批inspection索引，现场摘要及继续边界见[限定契约](../../evidence/su37u-hgp-persistent-mesh-20261105.json)；未写进程或调用游戏函数。

第二批源码原料及原200资源阶段输入位于本工作树`Temp/tasks/20261105-mod-next-build/`：`inspection/manifest.json`、`inspection.json`记录195个基础/皮肤类及明确补取依赖的原包与摘要，`profiles.json`/`layouts.json`保留47套配装和选位输入，`layout-review.json`保留候选筛选。`r3/source/`为200资源/400成员完整输入，同级清单登记摘要；`geometry-r4/`保留最终对称双MGP及承载架三视图；`r2/source/`和`runtime-r2.json`保留前次199资源输入，`r3/`追加ACTIVE内移架；`geometry-r2/`、`geometry-r2.json`和`geometry-r3/`保留前阶段图像与资格记录，`geometry-r1/`和`geometry-r1.json`保留先前不画承载架的同布局静态记录。`r1/`为ACTIVE原导出名大小写差异导致的中断阶段，原位保留，不当完整输入。原包未改，未编译或安装，结论只在[第二批源码候选](../engineering/multi-sp-mount-design.md#第二批mod机体源码候选2026-11-05未编译)维护。

下一批Mod机体筛查位于`C:/Users/83717/.codex/worktrees/mod-external-multi-sp/AC7_MultiSP/Temp/tasks/20261105-mod-next-batch/`。`survey-status.json`记录23入口及选件缺口；19个成功子目录各有`manifest.json`、`inspection.json`和只读解码原料，另4入口因同名覆盖停止而未认定完整。`survey.py`只调用既有离线提取器，`record.py`只生成不含原始资源的候选摘要。沿用历史扫描的原包，不下载、部署或修改原件；具体候选、借位与继续条件统一见[下一批筛选](../engineering/multi-sp-mount-design.md#第二批mod机体源码候选2026-11-05未编译)。

Mod首批模型原料与派生输入位于`C:/Users/83717/.codex/worktrees/mod-external-multi-sp/AC7_MultiSP/Temp/tasks/20261103-mod-external-multi-sp/`。`inspection-r3/manifest.json`记录基础蓝图、挂架、骨架、序列与弹体的精确原包位置和SHA256，`inspection.json`保留10机结构；`su35sx-static-eml.png`为真实炮体按末键蒙皮的固定姿态示意。前两次未完成的目录保留，不当作完整来源。原包沿用`E:/AC7_MultiSP/Temp/ace7-aircraft-static-20261020/paks/`及原版游戏PAK，只读未改。完整编译输入另存于该任务`runtime-resources/source/`，含121资源/242成员，同级`input-manifest.json`登记摘要；追加29份派生资源与原92份保持分开溯源。`geometry-r2/`保留r2九机真实模型三视图，`geometry-r1/`保留前次选位顺序。当前r5输入另存于本工作树`Temp/tasks/20261104-mod-sukhoi-refinement/resources-r5/source/`，含132资源/264成员，同级清单登记摘要，`geometry-r5/`保留当前九机三视图；`resources-r4/`和`geometry-r4/`保留前次MKS数量分配。`resources-r3/`、`geometry-r3/`及Git内r3来源/接触记录保留未采用的XLAA后腹借位阶段；其首尾接触原因及继续边界只在挂载设计维护。原料、派生输入和未编译源码均不等于已安装模型。维护结论只在[首批方案](../engineering/multi-sp-mount-design.md#mod外挂机体首批源码候选2026-11-03)。

J-15T beta6切SP停留续查位于本工作树`Temp/tasks/20261106-j15t-lasм-followup/`：`initial/manifest.json`登记15份日志/安装来源；`paused-r1/r2.json`、`update-r1/r2.json`为同一PID25332玩家的两次只读采样，`extra-components-r1.json`保留同LASM网格组件枚举。`runtime-r1.json`和`geometry-r1.json`对应当前静态借位来源，`geometry-r1/`有第二套三挂三视图；三个采集脚本仅申请0x410权限，不写进程或调用游戏函数。原料继续使用下方J-15T inspection，不增资源；准备器可用`--baseline-header`读取从7127dd7恢复到Temp的217资源生成表。具体现场结论、候选机制及未验证项仅在[挂载续修](../engineering/multi-sp-mount-design.md#j-15t第二套lasm静态承载续修2026-11-06未编译)维护。

J-15T原料位于本工作树`Temp/tasks/20261104-j15t-multi-sp/inspection/`，含原包基础类及十三皮肤的结构和摘要；`resources-r1/source/`为追加后的完整136资源/272成员输入，同级清单登记摘要。`alt-trigger/review.json`保留本机AlienWar Trigger选件与基础s05兵装/挂架导出的逐项比较；`geometry-r1/`保留两套三挂的真实模型三视图，`layout-evaluation-*`和`geometry-evaluation-r1/`保留早期静态选位依据。原包只读沿用`E:/AC7_MultiSP/Temp/ace7-aircraft-static-20261020/paks/052/`，不修改或部署。结论及继续条件统一见[J-15T方案](../engineering/multi-sp-mount-design.md#j-15t两套兵装2026-11-04未编译)。

beta3模型反馈现场及当时完整构建输入位于本工作树`Temp/tasks/20261104-j15t-su27m-live/`：`initial/manifest.json`记录PID31060日志/安装版及来源摘要；`j15t-flight-paused-r1.json`为按实时玩家控制器定位的s06任务7骨及原生池快照，采集脚本只申请0x410读取权限，不调用游戏函数。`layouts/source/`合并既有原包索引，`resources-r1/source/`为最新139资源/278成员输入，同级清单记摘要；`geometry-r1/`保留本轮三套布局三视图，借用XLAA与Body的接触核对另见`borrowed-xlaa-body-review.json`。只读现场和旧输入均保留，不操作运行中的游戏；结论及限制统一见[现场反馈段](../engineering/multi-sp-mount-design.md#beta3现场反馈与本轮修订2026-11-04源码候选未编译)。

## 先找哪一类

| 用途 | 本机位置 | 使用方法与边界 |
|---|---|---|
| Arkbird最后涂装切换冲突 | Temp/tasks/20261104-arkbird-feedback/ | 本机原包蓝图、PID 39068/38756/33892/36256故障快照，以及PID 32356只读输入绑定和原生入口采样；原始反馈日志位于E:/反馈/arkbrid/。原始材料不入Git，结论和待验证边界见[兼容性续研](../research/mod-aircraft-compatibility.md#arkbird最后涂装的sp换装冲突2026-11-04)。 |
| F-22未选8AAM的翼下吊舱 | `Temp/tasks/20261101-f22-unselected-pods/`；原网格JSON在`Temp/su30sm-fixed-mount-prototype/Temp/mount-assets-20261015-182045-025844/assets/pakchunk0-WindowsNoEditor/decoded/` | 前者保存PID32440既有只读快照及日志；后者保留`f22a_SWP3.json`和Skeleton副本，SHA256见[静态资格记录](../../evidence/f22-unselected-pods-20261102.json)。本轮生成前副本在修复树`Temp/tasks/20261102-f22-unselected-pods/`，均不入Git。唯一机制及继续条件见[挂载设计](../engineering/multi-sp-mount-design.md#f-22未选8aam的翼下吊舱修订源码候选)，不代表新候选已实测 |
| 简易姿态警示色只读核对 | `C:/Users/83717/.codex/worktrees/third-person-attitude/AC7_MultiSP/Temp/tasks/20261031-attitude-warning-color/` | 作者启动的PID38372，TextBlock颜色/泛光接口与原生函数体、控件和Slate颜色、祖先UserWidget染色快照；不写进程、不调用游戏函数、不注入输入，不入Git。恢复入口为inspect_text.py；结论与修订边界见[架构](../engineering/architecture.md#第三人称姿态指示器未发布候选) |
| 姿态指示器beta2加载失败日志 | `C:/Users/83717/.codex/worktrees/third-person-attitude/AC7_MultiSP/Temp/tasks/20261031-attitude-load-failure/` | PID23392的UE4SS/mod/native日志、安装版姿态Lua和VERSION快照，manifest记录来源及SHA256；仅文件只读采集，不入Git。根因及源码修订边界见[架构](../engineering/architecture.md#第三人称姿态指示器未发布候选)，原版资源沿用下一行的离线副本 |
| 第三人称姿态图与原生HUD核对 | `C:/Users/83717/.codex/worktrees/third-person-attitude/AC7_MultiSP/Temp/tasks/20261030-third-person-attitude/` | 原版HUD加密/解码副本、JSON及作者启动进程的只读快照与观察脚本；不入Git。转换使用既有`DOTNET_ROOT_X64=E:/AC7_MultiSP/tools/dotnet8`，首次漏设环境的超时记录保留。原始快照名沿当时用户称呼为first-person-paused，实际视角标志为2；不据此声称完成第一人称或新候选的实测。唯一机制与验证边界见[架构](../engineering/architecture.md#第三人称姿态指示器未发布候选) |
| Arsenal Bird主武器UAV现场 | Temp/tasks/20261030-arsenal-bird-observation/ | 2.26.2 beta6两进程日志、初始/20架在途/重启后只读快照和采集脚本，不入Git；来源与结论见[兼容性续研](../research/mod-aircraft-compatibility.md#arsenal-bird主武器uav与切换2026-10-30)。 |
| EA-18G与ADFX-00名称核对 | Temp/tasks/20261030-mod-weapon-names/ | 本机兼容表只读提取副本和采集脚本，不入Git；当前加载顺序与皮肤运行时类尚未核对，来源见[兼容性续研](../research/mod-aircraft-compatibility.md#ea-18g与adfx-00兵装名称2026-10-30)。 |
| 本体/DLC外挂机体候选输入 | `C:/Users/83717/.codex/worktrees/base-dlc-multi-sp/AC7_MultiSP/Temp/tasks/20261028-base-dlc-multi-sp/` | `native-source`为本机原版提取副本；`resources-r2`为13份新挂架，`cooked-audit`为实际编码回读；`mgp-single-pod-resources`为后续2份单MGP资源，`mgp-current-live`/`mgp-current-fire60`保只读现场，`mgp-native-*`保原生代码；`mount-assets-92/source`为当前92资源/184成员完整输入，旧`mount-assets-90/source`保留，父目录清单记录摘要。`resources-r1`仅为中间副本，保留未清理；不可作为整套输入。来源见[外挂机体候选](../engineering/multi-sp-mount-design.md#剩余外挂机体候选未发布待验证)，均未打包或安装 |

| 普通Su-57切换与关舱正常现场 | C:/Users/83717/.codex/worktrees/internal-bay-multisp/AC7_MultiSP/Temp/tasks/20261028-official-bay-live/ | 599次约60秒只读通道/姿态采样、两种显示状态切换日志、有限时长采集脚本及未采用的连续性精确补丁；不入Git。关舱正常，关闭状态动态采样漏采，来源和继续条件见[现场记录](../../evidence/su57-bay-live-observation-20261028.json)；命令中断不等于子进程立即终止，第二段已自行结束 |
| F35C关闭模型后舱门不闭合现场 | C:/Users/83717/.codex/worktrees/internal-bay-multisp/AC7_MultiSP/Temp/tasks/20261028-f35-bay-live/ | 作者启动的2.26.2 alpha1进程只读采样；玩家发现、Parts与本体/SWP2发布姿态、临时采集脚本及本次进程日志留本机，不入Git。初次旧命令地址失效，后按对象身份与控制器归属定位；结论见[挂载正文](../engineering/multi-sp-mount-design.md#官方内舱与活动机构续研2026-10-28未发布) |
| 当前77资源输入 | Temp/integration-2.23.0-refresh/Temp/mount-assets-2.23.0-refresh/source | 原位保留154成员；来源见[开发说明](../engineering/development.md)。旧2.14/2.20输入不能代替 |
| 挂载及动画待续原料 | Temp/remaining-native-mount-research/、Temp/mount-assets-*、Temp/f22a-*20261017-1144* | 原位保留；部分manifest和研究脚本读取绝对路径，搬动会使旧处理失败。具体方案见[研究索引](../research/README.md) |
| F-22 2026-10-29只读现场 | 本研究工作树`Temp/tasks/20261028-official-bay-live/`，`f22-stream-103123.jsonl`及配套快照；原始SWP3网格仍在上列挂载原料目录 | 记录当前beta的切换姿态、池与骨序；见[研究证据](../../evidence/f22-requested-bay-behavior-20261029.json)，原始记录不提交 |
| Su-57 beta3支架只读采样 | 本研究工作树`Temp/tasks/20261028-official-bay-live/pkfa-beta3-rack-140150.jsonl` | 作者操作4AAM、GPB、PLSL与MSL；[摘要与端点](../../evidence/pkfa-rack-retraction-endpoints-20261029.json)，原始数据不提交 |
| F-22本体骨架原料2026-10-29 | 本研究工作树`Temp/tasks/20261029-f22-body-asset/` | 原版本体及动画的提取副本和manifest；摘要与端点来源见[反馈端点](../../evidence/f22-feedback-animation-endpoints-20261029.json)，原始资源不提交 |
| 已封存工作树及冻结产物 | 工作区索引列出的Temp/integration-*及研究目录 | 原位保留；不要从文件夹名猜版本，也不要直接在封存树继续写。新工作从main开分支 |
| 未接收的原根目录资料 | Temp/preserved-local-20261023 | 27项原未提交资料与兼容现场；本身是Git工作树，不是普通临时文件 |
| 崩溃与诊断现场 | Temp/crash-capture-*、Temp/pw01-*及其他诊断目录 | 完整转储和现场原位保留，按回执定位；不能把普通退出记录当作已找到根因 |
| Su-57切换崩溃2026-10-29 | 本研究工作树`Temp/tasks/20261029-su57-crash-investigation/` | 原始日志快照及摘要见[初查](../../evidence/su57-switch-crash-20261029.json)，不可将此前PID转储当作本次现场 |
| alpha2性能与EML持续掉帧现场 | Temp/tasks/20261025-runtime-preview-performance/；Temp/tasks/20261025-eml-steady-performance/ | 前者保留基线、构建与首轮反馈日志；后者保留暂停对象/原生代码、两轮10秒主线程采样、部分栈展开、对照日志及分析脚本。原始进程数据不入Git，不凭Temp名称清理；结论见[性能评估](../research/runtime-performance.md)与[EML回执](../../evidence/cfa44-eml-steady-performance-20261025.json) |
| 垂直视角及座舱限制只读观察 | E:/AC7_MultiSP/Temp/tasks/20261030-camera-vertical-fix/ | 用户授权的三轮原始只读记录；仅第二轮第三人称捕获有效右杆和边界，游戏安装核心与beta1构建摘要一致。原始进程数据不入Git，结论见[视角研究](../research/camera-orbit-smoothing.md#2026-10-30垂直环绕与座舱修订候选) |
| 视角平滑与连续环绕只读现场 | C:/Users/83717/.codex/worktrees/camera-orbit-smoothing/AC7_MultiSP/Temp/tasks/20261026-camera-orbit-smoothing/ | 2026-10-26用户授权的原生输入/输出函数、常量分析、45/30/60秒观察与汇总脚本；原始进程数据不入Git，不凭Temp名称清理。有效输入仅覆盖第一/第三人称，座舱未实测；结论见[唯一研究正文](../research/camera-orbit-smoothing.md) |
| 安装器、Vortex与兼容研究 | Temp/delivery-*、Temp/vortex-*、Temp/compatibility-*等 | 保留现有来源与现场；安装器代码仍在独立分支，本轮未接收 |
| Mod机体分组续研 | Temp/tasks/20261023-mod-aircraft-compat/、backup/aircraft-mod-profiles-*；游戏根AC7AircraftProfiles/ | 本轮分组原料、未解析引用清单、安装快照和切换事务；按[续研正文](../research/mod-aircraft-compatibility.md)恢复，不清理分组库或把临时名称当可删依据 |
| Mod机体长按兼容静态原料 | Temp/tasks/20261024-mod-hold-switch-static/ | 作者附加类索引、历史按下/松开采样的离线反汇编及摘要；不含本轮进程采集，原始历史采样仍在归档位置，见[续研正文](../research/mod-aircraft-compatibility.md#长按武器切换键的附加功能) |
| CFA-50顶部舱门与早期效果现场 | Temp/tasks/20261024-cfa50-bay-effects/ | 2.25.2只读现场、本体骨骼/序列与已发布姿态对照、Parts分派及源码回执生成器；effects/native-drop保留早期效果与输入采样，后续恢复机制研究另见下条；旧现场的“未生成”解释已在续研正文纠正。资源、进程原始数据和个人状态不入Git，结论见[续研正文](../research/mod-aircraft-compatibility.md#cfa-50的eml与十字键) |
| CFA-50机体ECM与僚机ESM机制 | Temp/tasks/20261024-cfa50-ecm-lifecycle/ | 进程40308只读快照、原生调用链及离线摘要生成器；作者蓝图沿用20261023分组原料。加密磁盘代码反汇编不作依据，原始数据不入Git，见[机制正文](../research/mod-aircraft-compatibility.md#cfa-50机体ecm与僚机esm)和[回执](../../evidence/cfa50-ecm-esm-mechanism-20261024.json) |
| S32及同类IRCM、名称与F-14IA对比 | Temp/tasks/20261024-s32-ircm-weapon-names/ | 当前PAK索引、176条目录静态扫描、已解析蓝图、S32激活/自然结束只读快照与原生代码、F-14IA原包同字节对比；原料不入Git，结论见[续研正文](../research/mod-aircraft-compatibility.md#s32及同类ircm机库与多sp名称差异)及[回执](../../evidence/mod-aircraft-reference-and-ircm-audit-20261024.json) |
| SU-57、DarkStar与XFA-33舱门资源与源码记录 | Temp/tasks/20261024-bay-domain-static/；Temp/tasks/20261024-bay-domain-candidate/ | 后者保存限定候选的资源引用/摘要记录脚本；前者84份本体/挂架蓝图、Skeleton/Sequence与657行BoneConfig的只读导出、轨道消费者摘要和记录脚本；原料不入Git，设计见[挂载正文](../engineering/multi-sp-mount-design.md#多机舱门收尾源码候选待逐机验证)和[回执](../../evidence/bay-domain-multi-aircraft-static-20261024.json) |
| 已归组的散落脚本、报告和附件 | backup/local-assets-20261023/maintenance-scripts、reports、notes、misc等 | 保留原文件名，按下节清单从原路径或新路径检索；属于历史材料，不作为现行构建入口 |
| 旧检查、安装暂存与编译中间件 | 同归档根verification-fixtures、empty-staging、build-output | 集中保存旧检查副本、空暂存目录及build-ui对象文件；不是源码，也不表示本轮运行过检查 |
| 个人资料、安装保护与历史恢复 | backup/内原有各目录 | 保持原位，不合并覆盖不同次备份；项目级恢复入口见[归档说明](README.md) |

## 按原文件名定位

主页及发布新增材料见[主页资产](../project/pages-site.md#现有资产及接收状态)：`Temp/tasks/20261024-release-2.25.2/`是本次EXE、Nexus通用ZIP和新主页发布材料；`Temp/tasks/20261024-updates-web-publish/`保留来源线程旧主页ZIP、清单及快照，`backup/pages-intake-20261024/`保留接收前备份。原资产清单是2026-10-23快照，不回写旧清单来假装包含这些后续材料。

[资产清单](../../evidence/local-assets-20261023.json)逐项列出整理前的原路径、整理后的实际路径、用途、大小、已知引用与处置。清单是本机整理快照，不是文件运行时扫描结果；后续新文件仍需核对现场。

- 找旧脚本、截图或JSON时，先在清单搜索原文件名，再使用current字段的位置。原名保留，不会因分组而改名。
- 迁移的文件在移动前后核对了SHA256；完整成员清单、移动日志和核对结果留在`backup/local-assets-20261023/`。未移动的115GB级原料仅做目录、数量和大小盘点，没有重新读取全量字节核验。
- 仍按自身目录定位、被主线/安装器/保留Temp脚本引用、带链接或属于Git登记的目录，保持原位。源码中的旧资源默认路径没有因此自动更新。
- 历史脚本可能依赖旧源码、旧版本或原绝对路径。重放前先看引用及代码，必要时从归档复制回清单original位置；确认目标不存在或已单独备份，不覆盖当前成果。需要构建、测试、安装或运行游戏时仍按当次授权执行。
- `Temp/weapon-model-json`和`Temp/hud-assets`等旧脚本默认输入目前缺失；`remaining-native-mount-research/intake.json`也含已缺失工作树的旧路径。现存索引不证明这些原料已恢复，继续前先说明具体缺项。

## 后续文件怎么放

新任务的临时脚本、报告和截图统一放`Temp/tasks/日期-主题/`，不再直接写满Temp根目录。任务结束后把独有结论写入对应工程/研究正文；需要长期保留的原料和现场登记位置，不能只留一串聊天记录。

已经冻结、被回执引用或供研究处理的目录，不为目录美观再搬一次。目录名出现Temp不表示可以删除。清单中的“原位保留”与“归组保存”都不代表准许运行、安装或清理。

本轮整理保存原文件，没有永久删除或以压缩丢弃内容，也没有以释放空间为目标。大文件和本机工具继续留在本地，GitHub上传范围见[仓库与本机边界](../project/repository.md)。

三机续研的原版资源副本与现场采样保留在旧研究工作树 `C:/Users/83717/.codex/worktrees/internal-bay-multisp/AC7_MultiSP/Temp/tasks/20261028-official-bay-live/`；逐机位置和摘要见[挂载设计](../engineering/multi-sp-mount-design.md#yf-23su-47su-57-tgm静态续研)。

Su-47、YF-23撤除前源码差异保留在本研究工作树 `Temp/tasks/20261029-archive-su47-yf23/before-withdrawal.patch`；候选EXE和旧研究工作树的原始资料保持原位。摘要与继续条件见[反馈存档](../../evidence/three-bay-user-feedback-20261029.json)。
