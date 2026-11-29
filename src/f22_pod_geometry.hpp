// F-22原SWP3的翼下几何与腹舱由互斥刚性骨控制；仅处理已求值组件空间缩放。
#pragma once

void mountF22PodPrepare(LocalMountOwnership& lease,const Json& definition) {
    const auto& bones=definition.at("external_pod_bones");
    require(bones.size()==15 && lease.componentBoneNames.size()==30,"F22吊舱：骨隔离资格不符 / F22 pods: invalid bone qualification");
    std::bitset<30> seen;
    for(size_t i=0;i<bones.size();++i) {
        const int index=bones.at(i).at("index").get<int>();
        require(index>=0 && index<30 && !seen.test(index) &&
            definition.at("groups").at(2).at("bones").at(index).at("name")==bones.at(i).at("name"),
            "F22吊舱：骨序改变 / F22 pods: bone layout changed");
        seen.set(index);lease.f22PodBones[i]=index;lease.f22PodNames[i]=lease.componentBoneNames.at(index);
    }
    require(seen.test(0),"F22吊舱：缺少外部固定支撑 / F22 pods: missing exterior support bone");
    for(const auto& belly:lease.f22RackBellyAnimation)
        require(belly.index>0 && belly.index<30 && !seen.test(belly.index),"F22吊舱：与腹舱骨重叠 / F22 pods: overlaps belly bones");
    auto& api=lease.reflection;
    const auto bone=api.function(lease.component.address,"GetSocketBoneName","SkinnedMeshComponent",2);
    const auto input=api.field(bone.identity.address,"InSocketName","NameProperty",8,bone.size);
    const auto result=api.field(bone.identity.address,"ReturnValue","NameProperty",8,bone.size);
    MountAnimationReflection::separate(input,result);
    int checked=0;
    for(const auto& pair:lease.nativeSockets) {
        std::string label=LightMountBones::label(pair.second);
        for(char& c:label)if(c>='A' && c<='Z')c+=32;
        if(!definition.at("belly_socket_bones").contains(label))continue;
        alignas(16) std::array<unsigned char,256> params{};
        std::memcpy(params.data()+input.offset,&pair.second,8);api.invoke(lease.component,bone,params.data());
        MountAnimationReflection::SocketName actual{};std::memcpy(&actual,params.data()+result.offset,8);
        const auto expected=definition.at("belly_socket_bones").at(label).get<std::string>();
        require(LightMountBones::label(actual)==expected,"F22吊舱：腹舱挂点骨改变 / F22 pods: belly socket bone changed");
        ++checked;
    }
    require(checked==6,"F22吊舱：腹舱挂点不完整 / F22 pods: incomplete belly sockets");
    lease.f22PodHidden=api.function(lease.component.address,"IsBoneHiddenByName","SkinnedMeshComponent",2);
    lease.f22PodHiddenName=api.field(lease.f22PodHidden.identity.address,"BoneName","NameProperty",8,lease.f22PodHidden.size);
    lease.f22PodHiddenResult=api.boolean(lease.f22PodHidden.identity.address,"ReturnValue",lease.f22PodHidden.size);
    MountAnimationReflection::separate(lease.f22PodHiddenName,lease.f22PodHiddenResult.field);
    lease.f22PodsQualified=true;
}

void mountF22PodRestore(LocalMountOwnership& lease) {
    if(!lease.f22PodScales[0].owned && !lease.f22PodScales[1].owned)return;
    if(!mountAlive(lease.component)) {lease.f22PodScales={};return;}
    mountLocalCurrent(lease);
    // 只在归还时查询真实隐藏请求；不在发布回调中调用反射，也不把外部隐藏改成显示。
    std::array<bool,15> hidden{};
    for(size_t i=0;i<hidden.size();++i) {
        alignas(16) std::array<unsigned char,256> params{};
        std::memcpy(params.data()+lease.f22PodHiddenName.offset,&lease.f22PodNames[i],8);
        lease.reflection.invoke(lease.component,lease.f22PodHidden,params.data());
        hidden[i]=MountAnimationReflection::getBool(params.data(),lease.f22PodHiddenResult);
    }
    mountLocalCurrent(lease); // 反射调用后重新核对实例与实际缓冲，不使用旧数组地址。
    require(read<unsigned char>(lease.component.address+0x750)==1 &&
        read<int>(lease.component.address+0x724)==0 &&
        (read<int>(lease.component.address+0x720)==0 || read<int>(lease.component.address+0x720)==-1),
        "F22吊舱：归还姿态已共享 / F22 pods: restore pose is shared");
    for(size_t buffer=0;buffer<2;++buffer) {
        auto& saved=lease.f22PodScales[buffer];if(!saved.owned)continue;
        const Addr array=lease.component.address+0x728+buffer*16;
        const Addr data=read<Addr>(array);
        if(data!=saved.data) {saved={};continue;} // 原生已更换分配，旧指针不再解引用。
        require(data && read<int>(array+8)==30 && read<int>(array+12)>=30 && read<int>(array+12)<=1000 &&
            MountAnimationReflection::writable(data,30*48),"F22吊舱：归还缓冲无效 / F22 pods: invalid restore buffer");
        for(size_t i=0;i<saved.native.size();++i) {
            const Addr target=data+static_cast<Addr>(lease.f22PodBones[i])*48+32;
            std::array<float,3> current{};std::memcpy(current.data(),reinterpret_cast<void*>(target),12);
            if(!hidden[i] && current==std::array<float,3>{})
                std::memcpy(reinterpret_cast<void*>(target),saved.native[i].data(),12);
        }
        saved={}; // 只归还仍等于本模块零缩放的项；已被原生更新的值保持原样。
    }
}

void mountF22PodBeforePublish(void* component) noexcept {
    if(GetCurrentThreadId()!=mountGameThread.load() || !runtimeEnabled || !fixedMountEnabled ||
       fixedMountFailed || controlledWeaponSwitch)return;
    const Addr object=reinterpret_cast<Addr>(component);
    FixedMountState* state=nullptr;
    if(mountPreview.active && !mountPreview.failed && !mountPreview.nativeOnly && mountPreview.layout.bound &&
       mountPreview.layout.local && mountPreview.layout.local->component.address==object)state=&mountPreview.layout;
    else if(fixedMount.bound && !fixedMount.rebuilding && !mountPreviewOwnsTask() && fixedMount.local &&
            fixedMount.local->component.address==object)state=&fixedMount;
    if(!state || state->aircraft!=MountAircraft::F22a || state->kindsMask!=3 || !(state->rackMask&4u))return;
    auto& lease=*state->local;
    if(!lease.owned || !lease.f22PodsQualified || lease.f22SideFault)return;
    try {
        mountLocalCurrent(lease);
        const NativeReadBatch memory;
        const Addr base=reinterpret_cast<Addr>(GetModuleHandleW(nullptr));
        const int index=memory.read<int>(object+0x748),published=memory.read<int>(object+0x74c);
        if(memory.read<unsigned char>(object+0x828)!=1 || memory.read<unsigned>(object+0xd24)!=
           static_cast<unsigned>(memory.read<uint64_t>(base+0x3ac5520)))return;
        require(memory.read<unsigned char>(object+0x750)==1 && index>=0 && index<2 && published>=0 && published<2 && index!=published,
            "F22吊舱：不是独立待发布缓冲 / F22 pods: invalid pending pose buffer");
        require(memory.read<int>(object+0x724)==0 &&
            (memory.read<int>(object+0x720)==0 || memory.read<int>(object+0x720)==-1),
            "F22吊舱：姿态已共享 / F22 pods: pose is shared");
        const Addr array=object+0x728+static_cast<Addr>(index)*16,data=memory.read<Addr>(array);
        require(data && memory.read<int>(array+8)==30 && memory.read<int>(array+12)>=30 && memory.read<int>(array+12)<=1000 &&
            MountAnimationReflection::writable(data,30*48),"F22吊舱：姿态缓冲无效 / F22 pods: invalid pose storage");
        auto& saved=lease.f22PodScales[index];
        if(saved.data!=data)saved={};
        std::array<std::array<float,3>,15> current{};
        for(size_t i=0;i<current.size();++i) {
            std::memcpy(current[i].data(),reinterpret_cast<void*>(data+static_cast<Addr>(lease.f22PodBones[i])*48+32),12);
            for(float value:current[i])require(std::isfinite(value) && std::abs(value)<=1000,
                "F22吊舱：缩放无效 / F22 pods: invalid native scale");
        }
        require(memory.read<unsigned char>(object+0x828)==1 && memory.read<int>(object+0x748)==index && memory.read<int>(object+0x74c)==published &&
            memory.read<Addr>(array)==data,"F22吊舱：写入前缓冲改变 / F22 pods: pose changed before write");
        for(size_t i=0;i<current.size();++i)
            if(!saved.owned || current[i]!=std::array<float,3>{})saved.native[i]=current[i];
        saved.data=data;saved.owned=true; // 完成预检后才取得责任，写入阶段不再调用引擎。
        const std::array<float,3> zero{};
        for(int bone:lease.f22PodBones)
            std::memcpy(reinterpret_cast<void*>(data+static_cast<Addr>(bone)*48+32),zero.data(),12);
    }catch(const std::exception& error) {
        lease.poseFailureStage="f22_external_pods";
        size_t n=0;while(n+1<lease.poseFailure.size() && error.what()[n])++n;
        if(error.what()[n])while(n && (static_cast<unsigned char>(error.what()[n])&0xc0)==0x80)--n;
        std::memcpy(lease.poseFailure.data(),error.what(),n);lease.poseFailure[n]=0;lease.f22SideFault=true;
    }catch(...) {
        lease.poseFailureStage="f22_external_pods";lease.f22SideFault=true;
    } // 已有维护/归还路径收尾，不在发布栈中重绑、反射或写日志。
}
