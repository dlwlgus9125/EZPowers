// 하루폰 시뮬레이터 설치 파일. 쓰는 법: node harusim-setup.mjs
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { inflateSync } from "node:zlib";

const PACKED = "";
const folder = join(process.env.LOCALAPPDATA, "Programs", "HaruSim");
const simulator = join(folder, "harusim.mjs");
mkdirSync(folder, { recursive: true });
writeFileSync(simulator, inflateSync(Buffer.from(PACKED, "base64")));
console.log(`하루폰 시뮬레이터를 깔았습니다. 쓰는 법: node "${simulator}" --help`);
