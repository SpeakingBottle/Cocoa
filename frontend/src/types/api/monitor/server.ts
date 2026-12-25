/**
 * 服务监控（/monitor/server）响应类型
 *
 * 对应后端 com.ruoyi.framework.web.domain.Server 及其内部类
 * （server 包的 Cpu / Mem / Jvm / Sys / SysFile）。
 */

/** CPU 相关信息 */
export interface ServerCpu {
  /** 核心数 */
  cpuNum: number;
  /** 总使用率(%) */
  total: number;
  /** 系统使用率(%) */
  sys: number;
  /** 用户使用率(%) */
  used: number;
  /** 当前等待率(%) */
  wait: number;
  /** 当前空闲率(%) */
  free: number;
}

/** 内存相关信息 */
export interface ServerMem {
  /** 总内存(G) */
  total: number;
  /** 已用内存(G) */
  used: number;
  /** 剩余内存(G) */
  free: number;
  /** 使用率(%) */
  usage: number;
}

/**
 * JVM 相关信息
 *
 * 注：used / usage / name / startTime / runTime / inputArgs 在后端是由字段计算得来的
 * getter（非存储字段），Jackson 照样序列化输出，故此处与其余字段一并声明。
 */
export interface ServerJvm {
  /** 当前JVM占用的内存总数(M) */
  total: number;
  /** JVM最大可用内存总数(M) */
  max: number;
  /** JVM空闲内存(M) */
  free: number;
  /** JVM已用内存(M) */
  used: number;
  /** JVM内存使用率(%) */
  usage: number;
  /** JDK名称 */
  name: string;
  /** JDK版本 */
  version: string;
  /** JDK路径 */
  home: string;
  /** JVM启动时间 */
  startTime: string;
  /** JVM运行时长 */
  runTime: string;
  /** 运行参数 */
  inputArgs: string;
}

/** 服务器相关信息 */
export interface ServerSys {
  /** 服务器名称 */
  computerName: string;
  /** 服务器IP */
  computerIp: string;
  /** 项目路径 */
  userDir: string;
  /** 操作系统 */
  osName: string;
  /** 系统架构 */
  osArch: string;
}

/** 磁盘相关信息 */
export interface ServerSysFile {
  /** 盘符路径 */
  dirName: string;
  /** 盘符类型 */
  sysTypeName: string;
  /** 文件类型 */
  typeName: string;
  /** 总大小 */
  total: string;
  /** 剩余大小 */
  free: string;
  /** 已经使用量 */
  used: string;
  /** 资源的使用率(%) */
  usage: number;
}

/** 服务器监控信息（/monitor/server 响应的 data） */
export interface SysServer {
  /** CPU 信息 */
  cpu: ServerCpu;
  /** 内存信息 */
  mem: ServerMem;
  /** JVM 信息 */
  jvm: ServerJvm;
  /** 服务器信息 */
  sys: ServerSys;
  /** 磁盘信息 */
  sysFiles: ServerSysFile[];
}
