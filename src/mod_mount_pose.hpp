// Mod固定炮体与骨挂点更新租约；不修改原生炮口或兵装参数。
#pragma once

struct MountSocketRefreshPose {
    MountIdentity component,parent;
    uint64_t socket{};
    std::array<float,3> location{},rotation{};
};
std::map<Addr,MountSocketRefreshPose> mountSocketRefreshPending;
std::map<Addr,MountIdentity> mountChangedRackPending;
MountAnimationReflection::Pose mountSocketRefreshTransform(const std::array<float,3>& position,const std::array<float,3>& rotation) {
    // 与离线几何核对的UE Rotator转换同源；角度等价不能用欧拉角字节相同来判断。
    constexpr double halfRadians=3.14159265358979323846/360.;
    const double p=rotation[0]*halfRadians,y=rotation[1]*halfRadians,r=rotation[2]*halfRadians;
    const double sp=std::sin(p),cp=std::cos(p),sy=std::sin(y),cy=std::cos(y),sr=std::sin(r),cr=std::cos(r);
    MountAnimationReflection::Pose pose;pose.position=position;pose.scale={1,1,1};
    pose.rotation={static_cast<float>(cr*sp*sy-sr*cp*cy),static_cast<float>(-cr*sp*cy-sr*cp*sy),
        static_cast<float>(cr*cp*sy-sr*sp*cy),static_cast<float>(cr*cp*cy+sr*sp*sy)};
    return pose;
}
bool mountChangedSocketsPending(const MountMeshOverride& item) {return mountChangedRackPending.count(item.component.address)!=0;}
void mountRefreshChangedSockets(const MountMeshOverride& item) {
    require(item.changedSockets && !item.changedSocketNames.empty() && mountAlive(item.component),"调整挂架：原组件失效或挂点登记缺失");
    const auto pending=mountChangedRackPending.emplace(item.component.address,item.component);
    require(mountSameIdentity(pending.first->second,item.component),"内移挂架：旧实例刷新仍待归还，请重启游戏");
    MountAnimationReflection api;api.bindSdk();
    const auto cls=mountIdentity(read<Addr>(item.component.address+0x10));
    const auto children=api.field(cls.address,"AttachChildren","ArrayProperty",16,api.typeSize(cls.address),true);
    const Addr array=item.component.address+children.offset,data=read<Addr>(array);const int count=read<int>(array+8),capacity=read<int>(array+12);
    require(count>=0 && count<=256 && capacity>=count && capacity<=4096,"内移挂架：子组件数组无效");
    if(count)checkMemory(data,static_cast<size_t>(count)*8);
    for(int i=0;i<count;++i) {
        const Addr child=read<Addr>(data+i*8);
        if(!child || read<Addr>(child+0x100)!=item.component.address || !mountClassIs(child,"StaticMeshComponent","/Script/Engine"))continue;
        const auto identity=mountIdentity(child);const auto socket=read<uint64_t>(child+0x108);auto name=mountNameIndex(static_cast<unsigned>(socket));
        for(char& c:name)if(c>='A' && c<='Z')c+=32;
        const bool changed=std::find(item.changedSocketNames.begin(),item.changedSocketNames.end(),name)!=item.changedSocketNames.end();
        const bool unchanged=std::find(item.unchangedSocketNames.begin(),item.unchangedSocketNames.end(),name)!=item.unchangedSocketNames.end();
        require((socket>>32)==0 && (changed || unchanged),"调整挂架：出现未登记子挂点");
        if(!changed)continue; // 不刷新未修改的原生Socket，也不改其局部姿态。
        mountRequireNoCollision(child);
        const Addr type=read<Addr>(child+0x10);const int size=api.typeSize(type);
        const auto location=api.field(type,"RelativeLocation","StructProperty",12,size,true);
        const auto rotation=api.field(type,"RelativeRotation","StructProperty",12,size,true);
        auto existing=mountSocketRefreshPending.find(child);
        if(existing==mountSocketRefreshPending.end()) {
            MountSocketRefreshPose pose{identity,item.component,socket};
            std::memcpy(pose.location.data(),reinterpret_cast<void*>(child+location.offset),12);
            std::memcpy(pose.rotation.data(),reinterpret_cast<void*>(child+rotation.offset),12);
            for(float v:pose.location)require(std::isfinite(v) && std::abs(v)<10000,"内移挂架：原相对位置无效");
            for(float v:pose.rotation)require(std::isfinite(v),"内移挂架：原相对旋转无效");
            existing=mountSocketRefreshPending.emplace(child,pose).first;
        }
        const auto pose=existing->second;
        require(mountSameIdentity(pose.component,identity) && mountSameIdentity(pose.parent,item.component) && pose.socket==socket,
            "内移挂架：刷新责任仍待归还，请重启游戏");
        const auto function=api.function(child,"K2_SetRelativeLocation","SceneComponent",4);
        const auto locInput=api.field(function.identity.address,"NewLocation","StructProperty",12,function.size);
        const auto sweep=api.boolean(function.identity.address,"bSweep",function.size);
        const auto teleport=api.boolean(function.identity.address,"bTeleport",function.size);
        MountAnimationReflection::separate(locInput,sweep.field);MountAnimationReflection::separate(locInput,teleport.field);
        auto current=[&] {
            require(mountAlive(identity) && read<Addr>(child+0x100)==pose.parent.address && read<uint64_t>(child+0x108)==socket,"内移挂架：子组件身份改变");
        };
        auto apply=[&](std::array<float,3> value) {
            current();
            alignas(16) std::array<unsigned char,512> params{};require(function.size<=static_cast<int>(params.size()),"内移挂架：位置接口过大");
            std::memcpy(params.data()+locInput.offset,value.data(),12);
            MountAnimationReflection::putBool(params.data(),sweep,false);MountAnimationReflection::putBool(params.data(),teleport,true);
            api.invoke(identity,function,params.data());
        };
        auto restored=[&](const char* stage) {
            current();std::array<float,3> actualLocation{},actualRotation{};
            std::memcpy(actualLocation.data(),reinterpret_cast<void*>(child+location.offset),12);
            std::memcpy(actualRotation.data(),reinterpret_cast<void*>(child+rotation.offset),12);
            const bool matches=dualsp::common_bay::native_parts::matchesComponentEndPose(
                mountSocketRefreshTransform(actualLocation,actualRotation),mountSocketRefreshTransform(pose.location,pose.rotation),{.01f,.001f,0.f});
            if(!matches)nativeLog(Json{{"event","MOUNT_SOCKET_REFRESH_MISMATCH"},{"stage",stage},{"component_index",identity.index},
                {"socket",name},{"actual_location",actualLocation},{"expected_location",pose.location},
                {"actual_rotation",actualRotation},{"expected_rotation",pose.rotation},
                {"distance_tolerance",.01f},{"angle_radians_tolerance",.001f}}.dump());
            return matches;
        };
        try {
            // 只借位置接口刷新，不重复写旋转；原生变换往返允许有限浮点误差及等价角度。
            auto nudge=pose.location;nudge[0]+=.1f;apply(nudge);apply(pose.location);
            require(restored("refresh"),"内移挂架：原相对姿态未归还");
            mountSocketRefreshPending.erase(child);
        }catch(...) {
            // 失败保留基线；补偿后仍核对位置和朝向，不能把接口返回当成归还成功。
            try {apply(pose.location);require(restored("rollback"),"内移挂架：补偿后姿态不符");}
            catch(...) {throw std::runtime_error("内移挂架：相对姿态归还失败，请重启游戏");}
            throw;
        }
    }
    require(read<Addr>(array)==data && read<int>(array+8)==count && read<int>(array+12)==capacity,"内移挂架：刷新期间子数组改变");
    for(const auto& pair:mountSocketRefreshPending)require(!mountSameIdentity(pair.second.parent,item.component),"内移挂架：子组件刷新仍待归还，请重启游戏");
    mountChangedRackPending.erase(item.component.address);
}

struct ModMountPoseOwnership {
    MountIdentity plane,base,component,componentClass,mesh,skeleton;
    size_t rackOffset{},meshOffset{},skeletonOffset{};
    X02MountPose pose;
    const Json* contract{}; // 第二批局部姿态来自不可变生成表；旧炮体仍走原契约。
};
bool mountModPoseWriting=false;
struct ModMountPoseWriteScope {
    bool prior{mountModPoseWriting};
    ModMountPoseWriteScope() { mountModPoseWriting=true; }
    ~ModMountPoseWriteScope() { mountModPoseWriting=prior; }
};

void mountModPoseCurrent(const ModMountPoseOwnership& lease) {
    const MountIdentityBatch ids;
    require(ids.alive(lease.plane) && ids.alive(lease.base) && ids.alive(lease.component) &&
        ids.alive(lease.componentClass) && ids.alive(lease.mesh) && ids.alive(lease.skeleton),"Mod固定炮体：实例或资源身份失效");
    require(ids.read<Addr>(lease.plane.address+lease.rackOffset)==lease.component.address &&
        ids.read<Addr>(lease.plane.address+0x1ae0)==lease.base.address &&
        ids.read<Addr>(lease.component.address+0x100)==lease.base.address &&
        ids.read<Addr>(lease.component.address+0x10)==lease.componentClass.address &&
        ids.read<Addr>(lease.component.address+lease.meshOffset)==lease.mesh.address &&
        ids.read<Addr>(lease.mesh.address+lease.skeletonOffset)==lease.skeleton.address,
        "Mod固定炮体：挂架、父链或骨架改变");
}

std::vector<MountAnimationReflection::SocketName> mountModQualifyBones(MountAnimationReflection& api,MountIdentity component,const Json& expected) {
    using R=MountAnimationReflection;
    const auto count=api.function(component.address,"GetNumBones","SkinnedMeshComponent",1);
    const auto countResult=api.field(count.identity.address,"ReturnValue","IntProperty",4,count.size);
    const auto bone=api.function(component.address,"GetBoneName","SkinnedMeshComponent",2);
    const auto index=api.field(bone.identity.address,"BoneIndex","IntProperty",4,bone.size);
    const auto boneResult=api.field(bone.identity.address,"ReturnValue","NameProperty",8,bone.size);
    const auto parent=api.function(component.address,"GetParentBone","SkinnedMeshComponent",2);
    const auto parentInput=api.field(parent.identity.address,"BoneName","NameProperty",8,parent.size);
    const auto parentResult=api.field(parent.identity.address,"ReturnValue","NameProperty",8,parent.size);
    R::separate(index,boneResult);R::separate(parentInput,parentResult);
    alignas(16) std::array<unsigned char,256> params{};
    api.invoke(component,count,params.data());int actual{};std::memcpy(&actual,params.data()+countResult.offset,4);
    require(actual>0 && actual<=64 && expected.size()==static_cast<size_t>(actual),"Mod骨架：骨数改变");
    std::vector<R::SocketName> names;
    for(int i=0;i<actual;++i) {
        params={};std::memcpy(params.data()+index.offset,&i,4);api.invoke(component,bone,params.data());
        R::SocketName name{};std::memcpy(&name,params.data()+boneResult.offset,8);
        require(LightMountBones::label(name)==expected.at(i).at("name").get<std::string>(),"Mod骨架：骨名或骨序改变");
        names.push_back(name);params={};std::memcpy(params.data()+parentInput.offset,&name,8);api.invoke(component,parent,params.data());
        R::SocketName found{};std::memcpy(&found,params.data()+parentResult.offset,8);const int p=expected.at(i).at("parent").get<int>();
        require(p>=-1 && p<i && (p<0?LightMountBones::label(found)=="None":LightMountBones::same(found,names.at(p))),
            "Mod骨架：骨父链改变");
    }
    return names;
}

void mountModPoseBind(FixedMountState& state) {
    require((state.aircraft==MountAircraft::ModSu35sx || state.aircraft==MountAircraft::ModJ15t) && (state.kindsMask&4u),"Mod固定炮体：不在限定组合");
    const auto& profile=mountExpansionDefinition(state.aircraft).at("static_pose");
    const auto code=profile.at("code").get<std::string>();
    require(profile.at("pool")==2 && code==(state.aircraft==MountAircraft::ModSu35sx?"su35sx":"j15t"),"Mod固定炮体：配置超出限定范围");
    const auto component=mountIdentity(read<Addr>(state.plane.address+state.rackOffsets[2]));
    // 补给预览与任务持有同一组件时，共用原生恢复基线，不能把单节点姿态再当成原生蓝图。
    for(auto* prior:{&fixedMount,&mountPreview.layout})if(prior!=&state && prior->modPose &&
        mountSameIdentity(prior->modPose->plane,state.plane) && mountSameIdentity(prior->modPose->component,component)) {
        mountModPoseCurrent(*prior->modPose);state.modPose=prior->modPose;return;
    }
    auto lease=std::make_shared<ModMountPoseOwnership>();
    lease->plane=state.plane;lease->base=state.weaponBase;lease->component=component;lease->rackOffset=state.rackOffsets[2];
    auto& api=lease->pose.api;api.bindSdk();
    const auto cls=read<Addr>(component.address+0x10);lease->componentClass=mountIdentity(cls);const int size=api.typeSize(cls);
    const auto meshField=api.field(cls,"SkeletalMesh","ObjectProperty",8,size,true);
    lease->meshOffset=meshField.offset;lease->mesh=mountIdentity(read<Addr>(component.address+meshField.offset));
    lease->skeletonOffset=mountProperty(lease->mesh.address,"Skeleton","ObjectProperty",8);
    lease->skeleton=mountIdentity(read<Addr>(lease->mesh.address+lease->skeletonOffset));
    const auto skeleton=profile.value("skeleton",code+"_SWP3_Skeleton");
    const auto package=profile.value("skeleton_package","/Game/Vehicles/Aircraft/"+code+"/"+skeleton);
    mountAnimatedResource(lease->skeleton.address,skeleton.c_str(),package.c_str(),"Skeleton");
    const auto names=mountModQualifyBones(api,component,profile.at("bones"));
    const auto emitters=profile.value("emitter_bones",std::vector<std::string>{"sp31"});
    for(const auto& emitter:emitters) {
        const auto found=std::find_if(names.begin(),names.end(),[&](auto name) {return LightMountBones::label(name)==emitter;});
        require(found!=names.end() && api.socketExists(component,*found),"Mod固定炮体：原生炮口骨缺失");
    }
    mountModPoseCurrent(*lease);state.modPose=lease; // 修改前先登记，失败由同一恢复路径归还。
}

void mountNextReferenceCheck(const ModMountPoseOwnership& lease,const Json& group) {
    const Addr component=lease.component.address;
    require(read<int>(component+0x724)==0 && (read<int>(component+0x720)==0 || read<int>(component+0x720)==-1),"局部静态架：存在未登记MasterPose");
    const int buffer=read<int>(component+0x74c);const auto frame=read<unsigned>(component+0xd24);
    require(buffer>=0 && buffer<=1,"局部静态架：发布索引无效");
    const Addr array=component+0x728+buffer*16,data=read<Addr>(array);
    const auto& bones=lease.contract->at("bones");const int count=read<int>(array+8),capacity=read<int>(array+12);
    require(count==static_cast<int>(bones.size()) && count<=capacity && capacity<=1024,"局部静态架：骨数组改变");
    checkMemory(data,bones.size()*48);
    for(const auto& socket:group.at("socket_transforms")) {
        const auto& label=socket.at("SocketName").get_ref<const std::string&>();size_t index=0;
        while(index<bones.size() && bones.at(index).at("name")!=label)++index;
        require(index<bones.size(),"局部静态架：参考发射骨缺失");std::array<float,12> raw{};
        std::memcpy(raw.data(),reinterpret_cast<void*>(data+index*48),48);
        MountAnimationReflection::Pose actual,expected;actual.rotation={raw[0],raw[1],raw[2],raw[3]};
        actual.position={raw[4],raw[5],raw[6]};actual.scale={raw[8],raw[9],raw[10]};expected.scale={1,1,1};
        expected.rotation=socket.at("Quaternion").get<std::array<float,4>>();const auto& p=socket.at("RelativeLocation");
        expected.position={p.at("X").get<float>(),p.at("Y").get<float>(),p.at("Z").get<float>()};
        require(dualsp::common_bay::native_parts::matchesComponentEndPose(actual,expected,{.01f,.001f,.001f}),"局部静态架：参考姿态不符");
    }
    require(read<int>(component+0x74c)==buffer && read<unsigned>(component+0xd24)==frame && read<Addr>(array)==data &&
        read<int>(array+8)==count && read<int>(array+12)==capacity,"局部静态架：采样期间缓冲改变");
}
void mountModPoseMaintain(FixedMountState& state) {
    mountJ15tCarrierMaintain(state);
    for(auto& item:state.nextPoses)if(item) {
        auto& lease=*item;mountModPoseCurrent(lease);
        if(lease.contract->at("mode")=="reference_guard") {
            mountNextReferenceCheck(lease,mountExpansionDefinition(state.aircraft).at("groups").at(lease.contract->at("pool").get<int>()));continue;
        }
        const auto& p=*lease.contract;ModMountPoseWriteScope writing;
        lease.pose.prepare(lease.component,lease.mesh,"f18b3",p.at("node").get_ref<const std::string&>().c_str(),p.at("length").get<float>(),&p);
        lease.pose.maintain();
    }
    if(!state.modPose)return;
    auto& lease=*state.modPose;mountModPoseCurrent(lease);
    const auto& p=mountExpansionDefinition(state.aircraft).at("static_pose");
    ModMountPoseWriteScope writing;
    lease.pose.prepare(lease.component,lease.mesh,p.at("code").get_ref<const std::string&>().c_str(),p.at("node").get_ref<const std::string&>().c_str(),p.at("length").get<float>());
    lease.pose.maintain(); // 同实例只补真实更新许可，不重播或切换动画模式。
}
void mountModPoseBeforeRebuild(FixedMountState& state) {
    mountJ15tCarrierBeforeRebuild(state);
    for(auto& item:state.nextPoses)if(item && item->pose.prepared) {ModMountPoseWriteScope writing;item->pose.releaseUpdate();}
    if(!state.modPose)return;
    ModMountPoseWriteScope writing;state.modPose->pose.releaseUpdate();
}
void mountModPoseRelease(FixedMountState& state) {
    mountJ15tCarrierRelease(state);
    for(auto& item:state.nextPoses)if(item) {
        if(item.use_count()>1) {item.reset();continue;}
        ModMountPoseWriteScope writing;item->pose.release();item.reset();
    }
    if(!state.modPose)return;
    if(state.modPose.use_count()>1) {state.modPose.reset();return;}
    ModMountPoseWriteScope writing;state.modPose->pose.release();state.modPose.reset();
}
void mountModPoseRemember(void* component,unsigned fields,bool tick) noexcept {
    if(mountModPoseWriting || GetCurrentThreadId()!=mountGameThread.load())return;
    mountJ15tCarrierRemember(component,fields,tick);
    for(auto* state:{&fixedMount,&mountPreview.layout})if(state->modPose && state->modPose->pose.updateOwned &&
        state->modPose->component.address==reinterpret_cast<Addr>(component))try {
        auto& lease=*state->modPose;mountModPoseCurrent(lease);
        if(fields&1u)lease.pose.nativeTick=tick;
        if(fields&2u)lease.pose.nativeNoSkeleton=(read<unsigned char>(lease.component.address+lease.pose.noSkeleton.field.offset)&lease.pose.noSkeleton.fieldMask)!=0;
    }catch(const std::exception& e) {state->error=e.what();}
    for(auto* state:{&fixedMount,&mountPreview.layout})for(auto& item:state->nextPoses)if(item && item->pose.updateOwned &&
        item->component.address==reinterpret_cast<Addr>(component))try {
        auto& lease=*item;mountModPoseCurrent(lease);
        if(fields&1u)lease.pose.nativeTick=tick;
        if(fields&2u)lease.pose.nativeNoSkeleton=(read<unsigned char>(lease.component.address+lease.pose.noSkeleton.field.offset)&lease.pose.noSkeleton.fieldMask)!=0;
    }catch(const std::exception& e) {state->error=e.what();}
}

bool mountHasModPose(const FixedMountState& state) {
    return state.j15tCarrier || state.modPose || std::any_of(state.nextPoses.begin(),state.nextPoses.end(),[](const auto& p){return bool(p);});
}
void mountNextPoseBind(FixedMountState& state,int pool,MountIdentity component,Addr mesh) {
    require(mountNextBatch(state.aircraft) && pool>=0 && pool<3,"局部静态架：不在登记范围");
    const auto& group=mountExpansionDefinition(state.aircraft).at("groups").at(pool);
    const auto& contract=group.at("static_pose");
    if(!(state.kindsMask&(1u<<pool)))return;
    for(auto* prior:{&fixedMount,&mountPreview.layout})if(prior!=&state && prior->nextPoses[pool] &&
        mountSameIdentity(prior->nextPoses[pool]->plane,state.plane) && mountSameIdentity(prior->nextPoses[pool]->component,component)) {
        require(prior->nextPoses[pool]->contract==&contract,"局部静态架：同实例姿态契约改变");
        mountModPoseCurrent(*prior->nextPoses[pool]);state.nextPoses[pool]=prior->nextPoses[pool];return;
    }
    auto lease=std::make_shared<ModMountPoseOwnership>();lease->contract=&contract;
    lease->plane=state.plane;lease->base=state.weaponBase;lease->component=component;lease->mesh=mountIdentity(mesh);
    lease->rackOffset=state.rackOffsets[pool];lease->componentClass=mountIdentity(read<Addr>(component.address+0x10));
    auto& api=lease->pose.api;api.bindSdk();
    lease->meshOffset=api.field(lease->componentClass.address,"SkeletalMesh","ObjectProperty",8,api.typeSize(lease->componentClass.address),true).offset;
    lease->skeletonOffset=mountProperty(mesh,"Skeleton","ObjectProperty",8);lease->skeleton=mountIdentity(read<Addr>(mesh+lease->skeletonOffset));
    mountAnimatedResource(lease->skeleton.address,contract.at("skeleton").get_ref<const std::string&>().c_str(),
        contract.at("skeleton_package").get_ref<const std::string&>().c_str(),"Skeleton");
    const auto names=mountModQualifyBones(api,component,contract.at("bones"));
    if(contract.at("mode")=="reference_guard")mountNextReferenceCheck(*lease,group);
    state.nextPoses[pool]=lease;mountModPoseCurrent(*lease);
}

// 第二套LASM架隐藏后仍是弹体父组件；只保留必要更新，不播放动画或拆写骨数组。
struct J15tCarrierOwnership {
    MountIdentity plane,base,component,componentClass,mesh,skeleton;
    size_t rackOffset{},meshOffset{},skeletonOffset{};
    MountAnimationReflection api;
    MountAnimationReflection::TickReader tickReader;
    MountAnimationReflection::Field refresh;
    MountAnimationReflection::BoolField noSkeleton;
    MountIdentity refreshEnum;
    unsigned char always{},nativeRefresh{},writtenRefresh{};
    bool updateOwned{},nativeNoSkeleton{},nativeTick{};
};
void mountJ15tCarrierCurrent(const FixedMountState& state) {
    if(!state.j15tCarrier)return;
    const auto& lease=*state.j15tCarrier;const MountIdentityBatch ids;
    require(ids.alive(lease.plane) && ids.alive(lease.base) && ids.alive(lease.component) &&
        ids.alive(lease.componentClass) && ids.alive(lease.mesh) && ids.alive(lease.skeleton),
        "J-15T载体：实例或资源身份失效");
    require(ids.read<Addr>(lease.plane.address+lease.rackOffset)==lease.component.address &&
        ids.read<Addr>(lease.plane.address+0x1ae0)==lease.base.address &&
        ids.read<Addr>(lease.component.address+0x10)==lease.componentClass.address &&
        ids.read<Addr>(lease.component.address+0x100)==lease.base.address &&
        ids.read<Addr>(lease.component.address+lease.meshOffset)==lease.mesh.address &&
        ids.read<Addr>(lease.mesh.address+lease.skeletonOffset)==lease.skeleton.address,
        "J-15T载体：父链、网格或骨架改变");
    require(ids.alive(lease.refresh.identity) && ids.alive(lease.refreshEnum) && ids.alive(lease.noSkeleton.field.identity) &&
        ids.read<int>(lease.refresh.identity.address+0x44)==lease.refresh.offset &&
        ids.read<int>(lease.refresh.identity.address+0x34)==1,"J-15T载体：骨刷新元数据改变");
}
void mountJ15tCarrierBind(FixedMountState& state,int pool,MountIdentity component,Addr mesh) {
    require(state.aircraft==MountAircraft::ModJ15tType2 && pool==2,"J-15T载体：不在限定配装");
    if(!(state.kindsMask&4u))return;
    const auto& group=mountExpansionDefinition(state.aircraft).at("groups").at(pool);
    // 同实例的任务/补给预览只持有一份恢复基线，不能把已强制的更新值当成原生值。
    for(auto* prior:{&fixedMount,&mountPreview.layout})if(prior!=&state && prior->j15tCarrier &&
        mountSameIdentity(prior->j15tCarrier->plane,state.plane) && mountSameIdentity(prior->j15tCarrier->component,component)) {
        require(prior->j15tCarrier->mesh.address==mesh,"J-15T载体：共享网格改变");
        mountJ15tCarrierCurrent(*prior);state.j15tCarrier=prior->j15tCarrier;return;
    }
    auto lease=std::make_shared<J15tCarrierOwnership>();
    auto& api=lease->api;api.bindSdk();
    lease->plane=state.plane;lease->base=state.weaponBase;lease->component=component;
    lease->componentClass=mountIdentity(read<Addr>(component.address+0x10));lease->mesh=mountIdentity(mesh);
    const int size=api.typeSize(lease->componentClass.address);
    lease->rackOffset=state.rackOffsets[pool];
    lease->meshOffset=api.field(lease->componentClass.address,"SkeletalMesh","ObjectProperty",8,size,true).offset;
    lease->skeletonOffset=mountProperty(mesh,"Skeleton","ObjectProperty",8);
    lease->skeleton=mountIdentity(read<Addr>(mesh+lease->skeletonOffset));
    const auto skeleton=group.at("skeleton").get<std::string>();
    const auto package=group.at("skeleton_package").get<std::string>();
    mountAnimatedResource(lease->skeleton.address,skeleton.c_str(),package.c_str(),"Skeleton");
    const auto names=mountModQualifyBones(api,component,group.at("bones"));
    // 已发布组件骨姿态无需经过世界坐标往返；任务的大坐标下仍保留原参考精度要求。
    // +728双缓冲及+74c读索引沿用既有原生发布读取，MasterPose必须明确为空。
    const auto master=api.field(lease->componentClass.address,"MasterPoseComponent","WeakObjectProperty",8,size,true);
    require(master.offset==0x720 && read<int>(component.address+master.offset+4)==0 &&
        (read<int>(component.address+master.offset)==0 || read<int>(component.address+master.offset)==-1),
        "J-15T载体：未登记的MasterPose依赖");
    const int buffer=read<int>(component.address+0x74c);
    const auto poseFrame=read<unsigned>(component.address+0xd24);
    require(buffer>=0 && buffer<=1,"J-15T载体：发布缓冲索引无效");
    const Addr array=component.address+0x728+buffer*16;
    const Addr data=read<Addr>(array);
    const int count=read<int>(array+8),capacity=read<int>(array+12);
    require(count==static_cast<int>(names.size()) && count<=capacity && capacity<=1024,
        "J-15T载体：发布骨数组与准确骨架不符");
    checkMemory(data,static_cast<size_t>(count)*48);
    for(const auto& socket:group.at("socket_transforms")) {
        const auto label=socket.at("SocketName").get<std::string>();
        const auto found=std::find_if(names.begin(),names.end(),[&](auto name) {return LightMountBones::label(name)==label;});
        require(found!=names.end(),"J-15T载体：LASM原生骨挂点缺失");
        MountAnimationReflection::Pose expected;expected.scale={1,1,1};
        expected.rotation=socket.at("Quaternion").get<std::array<float,4>>();
        const auto& p=socket.at("RelativeLocation");
        expected.position={p.at("X").get<float>(),p.at("Y").get<float>(),p.at("Z").get<float>()};
        const auto index=static_cast<size_t>(std::distance(names.begin(),found));
        std::array<float,12> raw{};std::memcpy(raw.data(),reinterpret_cast<void*>(data+index*48),48);
        MountAnimationReflection::Pose actual;
        actual.rotation={raw[0],raw[1],raw[2],raw[3]};actual.position={raw[4],raw[5],raw[6]};actual.scale={raw[8],raw[9],raw[10]};
        const bool matches=dualsp::common_bay::native_parts::matchesComponentEndPose(actual,expected,{.01f,.001f,.001f});
        if(!matches)nativeLog(Json{{"event","J15T_CARRIER_POSE_MISMATCH"},{"bone",label},{"source","published_component"},
            {"actual_position",actual.position},{"expected_position",expected.position},
            {"actual_rotation",actual.rotation},{"expected_rotation",expected.rotation}}.dump());
        require(matches,
            "J-15T载体：LASM挂点不在已核参考姿态");
    }
    require(read<unsigned>(component.address+0xd24)==poseFrame && read<int>(component.address+0x74c)==buffer && read<Addr>(array)==data &&
        read<int>(array+8)==count && read<int>(array+12)==capacity,"J-15T载体：采样期间发布缓冲改变");
    lease->noSkeleton=api.boolean(lease->componentClass.address,"bNoSkeletonUpdate",size,true);
    const auto pause=api.boolean(lease->componentClass.address,"bPauseAnims",size,true);
    require(lease->noSkeleton.field.offset==0x9b0 && lease->noSkeleton.fieldMask==2 &&
        pause.field.offset==0x9b0 && pause.fieldMask==4,"J-15T载体：骨更新位布局改变");
    lease->tickReader=api.bindTickReader(component,1);
    const char* property=MountAnimationReflection::find(lease->componentClass.address,"MeshComponentUpdateFlag")?
        "MeshComponentUpdateFlag":"VisibilityBasedAnimTickOption";
    lease->refresh=api.field(lease->componentClass.address,property,"ByteProperty",1,size,true);
    lease->refreshEnum=mountIdentity(MountAnimationReflection::refValue<Addr>(api.enumRef,lease->refresh.identity.address));
    const auto always=api.enumValue(lease->refreshEnum.address,property==std::string("MeshComponentUpdateFlag")?
        "EMeshComponentUpdateFlag":"EVisibilityBasedAnimTickOption","AlwaysTickPoseAndRefreshBones");
    require(always<=255,"J-15T载体：骨刷新枚举越界");lease->always=static_cast<unsigned char>(always);
    state.j15tCarrier=lease;mountJ15tCarrierCurrent(state);
}

void mountJ15tCarrierMaintain(FixedMountState& state) {
    if(!state.j15tCarrier)return;
    mountJ15tCarrierCurrent(state);auto& lease=*state.j15tCarrier;
    require(state.aircraft==MountAircraft::ModJ15tType2 && (state.kindsMask&4u),"J-15T载体：更新超出限定组合");
    mountAnimationInstallHooks(); // 观察原生停用请求；不启用完整共舱动画控制。
    const bool no=(read<unsigned char>(lease.component.address+lease.noSkeleton.field.offset)&lease.noSkeleton.fieldMask)!=0;
    const bool tick=lease.api.tickFast(lease.tickReader,1);
    const auto refresh=read<unsigned char>(lease.component.address+lease.refresh.offset);
    if(!lease.updateOwned) {
        lease.nativeNoSkeleton=no;lease.nativeTick=tick;lease.nativeRefresh=refresh;
        lease.writtenRefresh=refresh;lease.updateOwned=true; // 写入失败也保留归还责任。
    } else if(refresh!=lease.writtenRefresh)lease.nativeRefresh=refresh;
    ModMountPoseWriteScope writing;
    if(no)lease.api.writeComponentBool(lease.component,"bNoSkeletonUpdate",false);
    if(!tick)lease.api.setTick(lease.component,true);
    if(refresh!=lease.always) {
        require(MountAnimationReflection::writable(lease.component.address+lease.refresh.offset,1),"J-15T载体：骨刷新设置不可写");
        write<unsigned char>(lease.component.address+lease.refresh.offset,lease.always);
        lease.writtenRefresh=lease.always;
        require(read<unsigned char>(lease.component.address+lease.refresh.offset)==lease.always,"J-15T载体：骨刷新回读不同");
    }
    // 保留bPauseAnims、原动画模式/实例和参考骨姿态；隐藏架也须刷新其子弹体世界变换。
}
void mountJ15tCarrierBeforeRebuild(FixedMountState& state) {
    if(!state.j15tCarrier || !state.j15tCarrier->updateOwned)return;
    auto& lease=*state.j15tCarrier;
    if(!mountAlive(lease.component)) {lease.updateOwned=false;return;}
    mountJ15tCarrierCurrent(state);ModMountPoseWriteScope writing;
    std::string errors;
    auto attempt=[&](auto operation) {try {operation();}catch(const std::exception& e) {
        if(!errors.empty())errors+="；";errors+=e.what();}};
    attempt([&] {lease.api.writeComponentBool(lease.component,"bNoSkeletonUpdate",lease.nativeNoSkeleton);});
    attempt([&] {if(lease.api.tickFast(lease.tickReader,1)!=lease.nativeTick)lease.api.setTick(lease.component,lease.nativeTick);});
    attempt([&] {
        const Addr address=lease.component.address+lease.refresh.offset;const auto refresh=read<unsigned char>(address);
        if(refresh==lease.writtenRefresh && refresh!=lease.nativeRefresh) {
            require(MountAnimationReflection::writable(address,1),"J-15T载体：骨刷新归还不可写");
            write<unsigned char>(address,lease.nativeRefresh);
            require(read<unsigned char>(address)==lease.nativeRefresh,"J-15T载体：骨刷新归还回读不同");
        }
    });
    require(errors.empty(),errors.c_str());lease.updateOwned=false;
}
void mountJ15tCarrierRelease(FixedMountState& state) {
    if(!state.j15tCarrier)return;
    if(state.j15tCarrier.use_count()>1) {state.j15tCarrier.reset();return;}
    mountJ15tCarrierBeforeRebuild(state);state.j15tCarrier.reset();
}
void mountJ15tCarrierRemember(void* component,unsigned fields,bool tick) noexcept {
    for(auto* state:{&fixedMount,&mountPreview.layout})if(state->j15tCarrier && state->j15tCarrier->updateOwned &&
        state->j15tCarrier->component.address==reinterpret_cast<Addr>(component))try {
        mountJ15tCarrierCurrent(*state);auto& lease=*state->j15tCarrier;
        if(fields&1u)lease.nativeTick=tick;
        if(fields&2u)lease.nativeNoSkeleton=(read<unsigned char>(lease.component.address+lease.noSkeleton.field.offset)&lease.noSkeleton.fieldMask)!=0;
        // 原生停用的后续直接赋值完成后再补更新，避免在嵌套Tick回调中递归。
        auto* active=state;
        if(state==&fixedMount && mountPreviewOwnsTask()) {
            if(mountPreview.layout.j15tCarrier!=state->j15tCarrier)return;
            active=&mountPreview.layout;
        }
        if(!mountAnimationNativeDepth && active->bound && !active->rebuilding && !mountPreviewRestoring)
            mountJ15tCarrierMaintain(*active);
        return; // 共享租约只记录一次，不能再把刚恢复的更新位读成原生请求。
    }catch(const std::exception& error) {
        if(state==&mountPreview.layout)mountPreviewFail(error.what());else fixedMountFail(error.what());return;
    }
}
