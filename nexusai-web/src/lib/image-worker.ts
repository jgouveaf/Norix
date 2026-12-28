import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";

type Result = {raw: Buffer; reused: boolean};
type Pending = {resolve: (result: Result) => void; reject: (error: Error) => void;
  cleanup: () => void; bytes: Buffer; reused: boolean};

export class ImageWorker {
  private child?: ChildProcessWithoutNullStreams;
  private idle?: NodeJS.Timeout;
  private pending?: Pending;

  constructor(private readonly idleMs = 180_000, private readonly timeoutMs = 300_000,
    private readonly args = (folder: string) => ["-X","utf8","-m","native_engine.render",folder,"--worker"]) {}

  stop(reason = "RENDER") {
    clearTimeout(this.idle);
    const child = this.child;
    this.child = undefined;
    child?.kill();
    const job = this.pending;
    this.pending = undefined;
    job?.cleanup();
    job?.reject(new Error(reason));
  }

  private start(python: string, folder: string) {
    const child = spawn(python, this.args(folder), {
      windowsHide:true, stdio:["pipe","pipe","pipe"],
      env:{...process.env, PYTHONUTF8:"1", HF_HUB_OFFLINE:"1"}
    });
    this.child = child;
    child.stderr.resume();
    const fail = () => { if (this.child === child) this.stop(); };
    child.once("error", fail);
    child.stdin.on("error", fail);
    child.stdout.on("error", fail);
    child.once("close", code => {
      if (this.child === child) this.stop(code === 42 ? "VRAM" : "RENDER");
    });
    child.stdout.on("data", (chunk: Buffer) => {
      if (this.child !== child) return;
      const job = this.pending;
      if (!job || job.bytes.length + chunk.length > 1500004) return this.stop();
      job.bytes = Buffer.concat([job.bytes, chunk]);
      if (job.bytes.length < 4) return;
      const size = job.bytes.readUInt32BE();
      if (!size || size > 1500000 || job.bytes.length > size + 4) return this.stop();
      if (job.bytes.length < size + 4) return;
      this.pending = undefined;
      job.cleanup();
      this.idle = setTimeout(() => this.stop(), this.idleMs);
      this.idle.unref();
      job.resolve({raw:job.bytes.subarray(4), reused:job.reused});
    });
    return child;
  }

  async run(python: string, folder: string, payload: string, signal: AbortSignal) {
    signal.throwIfAborted();
    if (this.pending) throw new Error("BUSY");
    clearTimeout(this.idle);
    const reused = !!this.child;
    const child = this.child ?? this.start(python, folder);
    return new Promise<Result>((resolve, reject) => {
      const cancel = () => this.stop();
      const timeout = setTimeout(cancel, this.timeoutMs);
      this.pending = {resolve, reject, bytes: Buffer.alloc(0), reused, cleanup: () => {
        clearTimeout(timeout);
        signal.removeEventListener("abort", cancel);
      }};
      signal.addEventListener("abort", cancel, {once:true});
      child.stdin.write(payload + "\n");
    });
  }
}
