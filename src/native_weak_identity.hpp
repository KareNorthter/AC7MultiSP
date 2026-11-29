// 首次持有玩家/激活器时取得原生弱身份；不在逐帧校验或纯读取批次中调用。
#pragma once

MountIdentity mountRetainedIdentity(Addr object) {
    const auto before=mountIdentity(object);
    if(before.serial>0)return before; // 已有正序列号沿原身份读取路径，不增加分配、指纹检查或逐帧原生调用。
    require(before.serial==0,"原生弱身份：序列号无效 / Native weak identity: invalid serial number");
    const Addr base=reinterpret_cast<Addr>(GetModuleHandleW(nullptr));
    const auto live=[&](const MountIdentity& id) {
        const NativeReadBatch memory;
        const Addr entries=memory.read<Addr>(base+0x3bcfdb0);
        return mountAlive(id) && !(memory.read<unsigned>(entries+static_cast<Addr>(id.index)*24+8)&0x30000000u);
    };
    require(live(before),"原生弱身份：对象正在销毁 / Native weak identity: object is being destroyed");
    const DWORD boundThread=mountGameThread.load();
    const DWORD thread=boundThread?boundThread:session.gameThread;
    require(thread && thread==GetCurrentThreadId(),"原生弱身份：不在游戏线程 / Native weak identity: wrong game thread");
    verifyVersion();
    // Steam 9855922、PID11072只读核对的完整赋值/分配/取回实现；不依赖第三方DLL。
    // 全字节一致才调用，不追跳转、接受未知钩子或直接修改对象表。
    const auto qualified=[&](Addr rva,const char* hex) {
        const size_t count=std::strlen(hex)/2;
        checkMemory(base+rva,count);
        const auto* bytes=reinterpret_cast<const unsigned char*>(base+rva);
        const auto digit=[](char c)->unsigned {return c<='9'?static_cast<unsigned>(c-'0'):static_cast<unsigned>(c-'a'+10);};
        for(size_t i=0;i<count;++i)
            if(bytes[i]!=(digit(hex[2*i])*16+digit(hex[2*i+1])))return false;
        return true;
    };
    require(qualified(0xbd9030,"40534883ec20488bd94885d2741a8b520c8911488d0d566dff02e8211800008943044883c4205bc3c701ffffffffc74104000000004883c4205bc3") &&
        qualified(0xbda870,"40574883ec303b511c7d114863c2488d1440488b4110488d3cd0eb0233ff8b471085c0756c48895c2440bb01000000f00fc19998010000ffc381fbe80300007f3f448bcb4c8d0535f5df01ba3b010000488d0d69f6df01e8346ae2ff4c8d0d7df7df01895c242041b83b010000488d15acf8df01488d0d30a6df01e8a050e1ff33c0f00fb15f100f45d88bc3488b5c24404883c4305fc3") &&
        qualified(0xbe2ee0,"448b41044585c0746048631185d27859448b0dc5cefe02413bd17d4d4c8b15adcefe02488d0c52498d04ca4885c07439443940107533413bd17d19488d0c52498d04ca4885c0740ef74008000000300f94c2eb0433c032d233c984d2480f45c84885c97404488b01c333c0c3"),
        "原生弱身份：游戏入口改变 / Native weak identity: game entry changed");
    struct Weak { int index{-1},serial{}; } weak;
    static_assert(sizeof(Weak)==8);
    using Assign=void(*)(void*,void*);
    using Get=void*(*)(void*);
    // 原生FWeakObjectPtr赋值按需分配序列号；不自行写对象表或递增全局计数器。
    reinterpret_cast<Assign>(base+0xbd9030)(&weak,reinterpret_cast<void*>(object));
    const auto after=mountIdentity(object); // 原生调用后重新读取，不复用此前纯读取批次。
    require(after.address==before.address && after.index==before.index && after.serial>0 &&
        weak.index==after.index && weak.serial==after.serial && live(after) &&
        reinterpret_cast<Addr>(reinterpret_cast<Get>(base+0xbe2ee0)(&weak))==object,
        "原生弱身份：分配后身份不符 / Native weak identity: identity changed during assignment");
    nativeLog(Json{{"event","MOUNT_NATIVE_WEAK_IDENTITY"},{"index",after.index},{"before",0},{"after",after.serial}}.dump());
    return after;
}
