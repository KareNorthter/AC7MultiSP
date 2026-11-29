// 当前玩家的作者换装输入租约；不更改按键映射、其他绑定或共享蓝图。
#pragma once

struct ExternalSpInputProfile {
    const char* planeClass;
    const char* planePackage;
    const char* skinPrefix;
    const char* graphName;
    int graphSize;
    const char* actionName;
    const char* eventBase;
    int eventNumber; // FName内部编号；显示的尾号比它小1。
    unsigned char keyEvent; // 0按下，1松开。
    int graphEntry;
    unsigned char graphOpcode;
    int graphJumpOffset,graphJumpTarget; // 无独立跳转核对时offset为-1。
};
// 仅登记事件本身已核对为换SP的机体；其他机体保留现有外部换装保护。
constexpr ExternalSpInputProfile externalSpProfiles[]={
    {"AcePlayerPawn_arkb_C","/Game/Blueprint/Player/Pawn/AcePlayerPawn_arkb","AcePlayerPawn_arkb_s",
        "ExecuteUbergraph_AcePlayerPawn_arkb",3505,"INP_RadioOptionOn",
        "InpActEvt_INP_RadioOptionOn_K2Node_InputActionEvent",1,1,3284,0x14,3336,3045},
    {"AcePlayerPawn_f16f_C","/Game/Blueprint/Player/Pawn/AcePlayerPawn_f16f","AcePlayerPawn_f16f_s",
        "ExecuteUbergraph_AcePlayerPawn_f16f",235,"INP_RadioOptionOn",
        "InpActEvt_INP_RadioOptionOn_K2Node_InputActionEvent",1,0,34,0x0f,-1,0},
};
struct ExternalSpInputLease {
    ContinuousIdentity plane{},input{};
    uint64_t action{},event{},owner{};
    unsigned char keyEvent{};
    DWORD thread{};
    ULONGLONG checked{};
};
std::vector<ExternalSpInputLease> externalSpInputs; // 同一飞机可登记多个独立换装事件。

struct ExternalSpArray { Addr data{};int count{}; };
void externalSpQualifyLayout() {
    static bool qualified=false;
    if(qualified)return;
    verifyVersion();
    const auto fingerprint=[](Addr address) {
        checkMemory(address,128);uint64_t hash=14695981039346656037ull;
        for(size_t i=0;i<128;++i)hash=(hash^read<unsigned char>(address+i))*1099511628211ull;
        return hash;
    };
    // 两个原生入口分别检查绑定数组的增加和删除，覆盖数组偏移、元素步长及动作名位置。
    require(fingerprint(continuousBase()+0x16b58b0)==0x2610a0ea01452382ull &&
        fingerprint(continuousBase()+0x16ccd20)==0xe48cc45f7aad62cdull,
        "作者换装隔离：游戏输入绑定布局不匹配");
    qualified=true;
}
ExternalSpArray externalSpArray(Addr input) {
    const auto data=read<Addr>(input+0x158);
    const int count=read<int>(input+0x160),capacity=read<int>(input+0x164);
    require(data && count>0 && count<=capacity && capacity<=512,"作者换装隔离：输入绑定数组无效");
    checkMemory(data,static_cast<size_t>(count)*0xb0);
    return {data,count};
}
// 只查对应蓝图自己声明的函数；函数名的FName编号也须完全一致。
Addr externalSpFunction(Addr cls,uint64_t name) {
    Addr match{},field=read<Addr>(cls+0x38);
    int count=0;
    for(;field && count<1024;++count,field=read<Addr>(field+0x28)) {
        continuousIdentity(field);
        if(read<uint64_t>(field+0x18)==name && continuousName(read<Addr>(field+0x10))=="Function") {
            require(!match && read<Addr>(field+0x20)==cls,"作者换装隔离：事件归属不唯一");
            match=field;
        }
    }
    require(!field && match,"作者换装隔离：蓝图事件缺失或字段链无效");
    return match;
}
void externalSpQualifyEvent(Addr cls,uint64_t name,const ExternalSpInputProfile& profile) {
    const Addr event=externalSpFunction(cls,name);
    const Addr bytes=read<Addr>(event+0x48);
    const int count=read<int>(event+0x50),capacity=read<int>(event+0x54);
    require(bytes && count==40 && capacity>=count && capacity<=128,"作者换装隔离：事件脚本布局变化");
    const auto script=read<std::array<unsigned char,40>>(bytes);
    uint32_t entry{},graphIndex{},displayIndex{},graphNumber{};
    // 此版本虚拟函数指令中的名称含比较索引、显示索引和编号，共12字节。
    std::memcpy(&graphIndex,script.data()+19,4);std::memcpy(&displayIndex,script.data()+23,4);
    std::memcpy(&graphNumber,script.data()+27,4);
    std::memcpy(&entry,script.data()+32,4);
    require(script[0]==0x64 && script[9]==0x00 && script[18]==0x1b && script[31]==0x1d &&
        script[36]==0x16 && script[37]==0x04 && script[38]==0x0b && script[39]==0x53 &&
        graphNumber==0 && mountNameIndex(graphIndex)==profile.graphName &&
        mountNameIndex(displayIndex)==profile.graphName && entry==static_cast<unsigned>(profile.graphEntry),
        "作者换装隔离：事件脚本与已核对版本不符");
    const uint64_t graphName=static_cast<uint64_t>(graphIndex);
    const Addr graph=externalSpFunction(cls,graphName);
    const auto graphBytes=read<Addr>(graph+0x48);
    const int graphSize=read<int>(graph+0x50),graphCapacity=read<int>(graph+0x54);
    require(graphBytes && graphSize==profile.graphSize && graphCapacity>=graphSize && graphCapacity<=8192,
        "作者换装隔离：蓝图逻辑版本不符");
    require(profile.graphEntry>=0 && profile.graphEntry<graphSize &&
        read<unsigned char>(graphBytes+profile.graphEntry)==profile.graphOpcode,"作者换装隔离：换装入口已变化");
    if(profile.graphJumpOffset>=0) {
        require(profile.graphJumpOffset+5<=graphSize && read<unsigned char>(graphBytes+profile.graphJumpOffset)==0x06 &&
            read<int>(graphBytes+profile.graphJumpOffset+1)==profile.graphJumpTarget,"作者换装隔离：换装路径已变化");
    }
}
Addr externalSpFindRow(const ExternalSpInputLease& lease) {
    const auto array=externalSpArray(lease.input.address);
    Addr found{};
    for(int i=0;i<array.count;++i) {
        const Addr row=array.data+static_cast<Addr>(i)*0xb0;
        if(read<unsigned char>(row+0x10)==lease.keyEvent && read<uint64_t>(row+0xa0)==lease.owner &&
            read<uint64_t>(row+0xa8)==lease.event) {
            require(!found,"作者换装隔离：输入事件重复");found=row;
        }
    }
    require(found,"作者换装隔离：输入事件已消失");return found;
}
void externalSpRelease() {
    if(externalSpInputs.empty())return;
    std::vector<Addr> rows;rows.reserve(externalSpInputs.size());
    for(const auto& lease:externalSpInputs) {
        require(lease.thread==GetCurrentThreadId(),"作者换装隔离：归还线程不符");
        if(!continuousAlive(lease.input)) {rows.push_back(0);continue;} // 对象销毁后不读旧地址。
        const Addr row=externalSpFindRow(lease);
        const auto current=read<uint64_t>(row+8);
        require(current==0 || current==lease.action,"作者换装隔离：绑定已被其他模块修改");
        require(current || MountAnimationReflection::writable(row+8,sizeof(uint64_t)),"作者换装隔离：输入绑定不可归还");
        rows.push_back(current?0:row);
    }
    for(size_t i=0;i<rows.size();++i)if(rows[i])write<uint64_t>(rows[i]+8,externalSpInputs[i].action);
    externalSpInputs.clear();
    nativeLog("EXTERNAL_SP_INPUT_RELEASED");
}
void externalSpBind(Addr plane);
void externalSpValidate() {
    if(externalSpInputs.empty())return;
    const auto first=externalSpInputs.front();
    require(first.thread==GetCurrentThreadId(),"作者换装隔离：线程不符");
    const auto player=first.plane;
    if(!continuousAlive(player) || !continuousAlive(first.input)) {externalSpRelease();return;}
    if(read<Addr>(player.address+0x118)!=first.input.address) {
        externalSpRelease();externalSpBind(player.address);return;
    }
    require(read<Addr>(first.input.address+0x20)==player.address,"作者换装隔离：玩家输入组件归属已改变");
    for(auto& lease:externalSpInputs) {
        require(read<uint64_t>(externalSpFindRow(lease)+8)==0,"作者换装隔离：输入绑定已被其他模块修改");
        lease.checked=GetTickCount64();
    }
}
void externalSpBind(Addr plane) {
    require(session.gameThread && session.gameThread==GetCurrentThreadId() && session.plane==plane,
        "作者换装隔离：玩家会话或线程不符");
    if(!externalSpInputs.empty()) {
        const auto first=externalSpInputs.front();
        if(first.plane.address==plane && continuousAlive(first.plane) &&
            read<Addr>(plane+0x118)==first.input.address) {externalSpValidate();return;}
        externalSpRelease();
    }
    const Addr actualClass=read<Addr>(plane+0x10);
    // 非登记机型不遍历父链，也不触碰它们的输入组件。
    const auto actualName=continuousName(actualClass);
    bool candidate=false;
    for(const auto& p:externalSpProfiles)
        if(actualName==p.planeClass || actualName.rfind(p.skinPrefix,0)==0){candidate=true;break;}
    if(!candidate)return;
    std::vector<const ExternalSpInputProfile*> selected;Addr ownerClass{};
    Addr cls=actualClass;int depth=0;
    for(;cls && depth<64;++depth,cls=read<Addr>(cls+0x30)) {
        continuousIdentity(cls);
        for(const auto& p:externalSpProfiles)if(continuousClass(cls,p.planeClass,p.planePackage)) {
            require(!ownerClass || ownerClass==cls,"作者换装隔离：机体能力归属不唯一");
            selected.push_back(&p);ownerClass=cls;
        }
    }
    require(!cls,"作者换装隔离：机体继承链无效");
    if(selected.empty())return;
    externalSpQualifyLayout();
    const auto player=continuousIdentity(plane);
    require(player.serial>0,"作者换装隔离：玩家弱身份未就绪");
    const Addr input=read<Addr>(plane+0x118);
    require(input && read<Addr>(input+0x20)==plane &&
        continuousClassDerived(read<Addr>(input+0x10),"InputComponent","/Script/Engine"),
        "作者换装隔离：当前玩家输入组件无效");
    const auto retained=mountRetainedIdentity(input); // 先建立可安全归还的正序列号。
    const ContinuousIdentity inputId{retained.address,retained.index,retained.serial};
    require(continuousAlive(player) && continuousAlive(inputId) && read<Addr>(plane+0x118)==input &&
        read<Addr>(input+0x20)==plane,"作者换装隔离：绑定期间输入组件已变化");
    const auto array=externalSpArray(input);
    std::vector<ExternalSpInputLease> leases;std::vector<Addr> rows;
    for(const auto* profile:selected) {
        ExternalSpInputLease next;next.plane=player;next.input=inputId;next.thread=GetCurrentThreadId();
        next.owner=static_cast<uint32_t>(player.index) | (static_cast<uint64_t>(static_cast<uint32_t>(player.serial))<<32);
        next.keyEvent=profile->keyEvent;
        Addr row{};
        for(int i=0;i<array.count;++i) {
            const Addr candidate=array.data+static_cast<Addr>(i)*0xb0;
            const auto action=read<uint64_t>(candidate+8),event=read<uint64_t>(candidate+0xa8);
            if(read<unsigned char>(candidate+0x10)!=profile->keyEvent || read<uint64_t>(candidate+0xa0)!=next.owner ||
                static_cast<uint32_t>(action>>32)!=0 || static_cast<uint32_t>(event>>32)!=static_cast<unsigned>(profile->eventNumber) ||
                mountNameIndex(static_cast<unsigned>(action))!=profile->actionName ||
                mountNameIndex(static_cast<unsigned>(event))!=profile->eventBase)continue;
            require(!row,"作者换装隔离：输入事件重复");row=candidate;next.action=action;next.event=event;
        }
        require(row && next.action && next.event,"作者换装隔离：未找到已核对的机体事件");
        require(std::find(rows.begin(),rows.end(),row)==rows.end(),"作者换装隔离：能力登记指向同一事件");
        externalSpQualifyEvent(ownerClass,next.event,*profile);
        require(MountAnimationReflection::writable(row+8,sizeof(uint64_t)),"作者换装隔离：输入绑定不可写");
        next.checked=GetTickCount64();leases.push_back(next);rows.push_back(row);
    }
    require(mountNameIndex(0)=="None","作者换装隔离：空动作名称不符");
    externalSpInputs=std::move(leases); // 首次写入前登记全部归还责任。
    for(const Addr row:rows) {
        write<uint64_t>(row+8,0); // 仅动作名变为None；原生事件、委托和其他操作均不改。
        require(read<uint64_t>(row+8)==0,"作者换装隔离：输入绑定未生效");
    }
    nativeLog(Json{{"event","EXTERNAL_SP_INPUT_OWNED"},{"class",selected.front()->planeClass},{"bindings",rows.size()}}.dump());
}
