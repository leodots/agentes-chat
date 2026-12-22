import { cliVersionAtLeast } from "./plans";

/**
 * The one way a computer gets its coding CLIs (ADR 0228 §6): pure data, served by the server to every runner
 * (`clis.pins`, `CLI_COPIES_PROTOCOL`) and built into the runner for an older server or none. For each CLI, one
 * version and each system's build at the vendor's own address, with the vendor's hash of it (or, where the vendor
 * publishes none, the one we took when pinning it). A runner runs the person's own copy at this version or newer;
 * otherwise it fetches this build on demand, checks the hash, keeps it in its own folder and runs that one, never
 * touching the person's. `scripts/cli-pins.ts` rewrites the list from the vendors' latest stable releases (the
 * `cli-pins` workflow, daily, as a pull request).
 */
/**
 * The seven coding CLIs, and Git for Windows' portable build (`git`), which Claude Code needs on Windows for its shell
 * (Git Bash) and the runner fetches like a CLI there.
 */
export type PinCli = "claude" | "codex" | "cursor" | "opencode" | "grok" | "antigravity" | "devin" | "git";

export const PIN_CLIS: readonly PinCli[] = [
  "claude",
  "codex",
  "cursor",
  "opencode",
  "grok",
  "antigravity",
  "devin",
  "git",
];

/** A system the runner fetches for: `<os>-<cpu>`, `-musl` on a Linux with musl's libc. */
export type PinPlatform =
  | "darwin-arm64"
  | "darwin-x64"
  | "linux-x64"
  | "linux-arm64"
  | "linux-x64-musl"
  | "linux-arm64-musl"
  | "win32-x64"
  | "win32-arm64";

export const PIN_PLATFORMS: readonly PinPlatform[] = [
  "darwin-arm64",
  "darwin-x64",
  "linux-x64",
  "linux-arm64",
  "linux-x64-musl",
  "linux-arm64-musl",
  "win32-x64",
  "win32-arm64",
];

export interface CliBuild {
  /** The vendor's own https address of this build. */
  url: string;
  hash: { algorithm: "sha256" | "sha512"; value: string };
  /** `file`: the download is the program itself; else an archive unpacked into the copy's folder. */
  archive: "file" | "tar.gz" | "zip";
  /** Leading folders dropped while unpacking (a package whose files sit under one top folder). */
  strip?: number;
  /** The program, relative to the copy's folder (the file's own name for `file`). */
  executable: string;
  /**
   * Files the program is started with, before its own arguments, relative to the copy's folder: Cursor's Windows
   * package is `node.exe` and its `index.js` (its `.cmd` launcher goes through cmd.exe and PowerShell, whose command
   * line is too short for a prompt and requotes it).
   */
  launch?: string[];
  /**
   * The program is made from this file of the package after unpacking (a copy): MinGit ships GNU bash as
   * `usr/bin/sh.exe` only, and bash started as `sh` runs in POSIX mode.
   */
  from?: string;
}

export interface CliPin {
  version: string;
  builds: Partial<Record<PinPlatform, CliBuild>>;
}

export type CliPins = Record<PinCli, CliPin>;

/**
 * What keeps each CLI from updating itself while the runner runs it, set on every process the runner starts: a copy
 * that replaced itself mid-turn would no longer be the one checked, and the person's own updates through its own
 * updater, outside agentes.chat.
 */
export const CLI_NO_SELF_UPDATE: Readonly<Record<string, string>> = {
  DISABLE_AUTOUPDATER: "1",
  OPENCODE_DISABLE_AUTOUPDATE: "true",
  GROK_DISABLE_AUTOUPDATER: "1",
  AGY_CLI_DISABLE_AUTO_UPDATE: "true",
};

const sha256 = (value: string) => ({ algorithm: "sha256" as const, value });
const sha512 = (value: string) => ({ algorithm: "sha512" as const, value });

/**
 * Sources: Claude Code's `manifest.json` per version (sha256, what its installer checks); Codex's release
 * `codex-package_SHA256SUMS` (its Linux packages are musl builds, run on any libc); OpenCode's release assets' sha256;
 * Cursor's and Grok's builds, which come with no published hash, hashed when pinned; the Antigravity CLI's manifests
 * per platform, the ones its installers read (sha512); the Devin CLI's `manifest.json`, the one its installer reads
 * (sha256); MinGit's release assets' sha256. Six of the seven have a build for Windows (ADR 0228 §6); the Devin CLI's
 * Windows builds are left out, since there it doesn't read an account's folder as its home (ADR 0253), and a computer
 * brain with no build for a system doesn't run there (`brainRunsOn`). No build: the runner can't fetch that CLI there
 * and the apps say so (`cli_outdated`, `not_installed`).
 */
export const CLI_PINS: CliPins = {
  claude: {
    version: "2.1.352",
    builds: {
      "darwin-arm64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/darwin-arm64/claude",
        hash: sha256("366bea1a9845844a54b928f99fb746a1c1924c3eaceac684b9f601e7a65d5148"),
        archive: "file",
        executable: "claude",
      },
      "darwin-x64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/darwin-x64/claude",
        hash: sha256("172c1ec0299008064dc4247800cdfa93099a24d820832b159ca30295f8e4bdc0"),
        archive: "file",
        executable: "claude",
      },
      "linux-x64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/linux-x64/claude",
        hash: sha256("8bc94a846d365351c589c3e249b3c15de0f4fa7b17e32b903ad137d9cfdfa2fa"),
        archive: "file",
        executable: "claude",
      },
      "linux-arm64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/linux-arm64/claude",
        hash: sha256("c8cb45c2b0d99c8ff8c8d5c82bee3164a367da500de74635afb656278edf8588"),
        archive: "file",
        executable: "claude",
      },
      "linux-x64-musl": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/linux-x64-musl/claude",
        hash: sha256("ab4bf3550a626975d2460a1f779ab86458cb953de7c54e7450af44dee4c5cfcb"),
        archive: "file",
        executable: "claude",
      },
      "linux-arm64-musl": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/linux-arm64-musl/claude",
        hash: sha256("25faf184d030daada8f53e358b7d54f6b1f57a2e0937d8d7f1423c9213caede4"),
        archive: "file",
        executable: "claude",
      },
      "win32-x64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/win32-x64/claude.exe",
        hash: sha256("4302cbd6697cfa9e0d91c268092968c0b1b0b4e4a3865000d87e0d8c8381a7e7"),
        archive: "file",
        executable: "claude.exe",
      },
      "win32-arm64": {
        url: "https://downloads.claude.ai/claude-code-releases/2.1.352/win32-arm64/claude.exe",
        hash: sha256("5ef1ffd5b1f2db85d5e26724dfc2e931635e8c28be4782b21c3279ffe89f5a14"),
        archive: "file",
        executable: "claude.exe",
      },
    },
  },
  codex: {
    version: "0.179.0",
    builds: {
      "darwin-arm64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-aarch64-apple-darwin.tar.gz",
        hash: sha256("f5ddaf7d46079c0129c96a7f338aaa45720dc01ff0c27354c211e7beeecc9333"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "darwin-x64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-x86_64-apple-darwin.tar.gz",
        hash: sha256("5010d99ff76640592280ef1a9af4b784ea7dd035baddca03894bc32892c03f61"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "linux-x64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-x86_64-unknown-linux-musl.tar.gz",
        hash: sha256("415bdd1152999b6d54c36986fb8f0b6fcf0ed6dfd1fdeab6f3137273cf1eb3cf"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "linux-x64-musl": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-x86_64-unknown-linux-musl.tar.gz",
        hash: sha256("415bdd1152999b6d54c36986fb8f0b6fcf0ed6dfd1fdeab6f3137273cf1eb3cf"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "linux-arm64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-aarch64-unknown-linux-musl.tar.gz",
        hash: sha256("2e03124a73bd05e332fca1d82beccdcdc05890ec3629fba919aa4044bec7d179"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "linux-arm64-musl": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-aarch64-unknown-linux-musl.tar.gz",
        hash: sha256("2e03124a73bd05e332fca1d82beccdcdc05890ec3629fba919aa4044bec7d179"),
        archive: "tar.gz",
        executable: "bin/codex",
      },
      "win32-x64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-x86_64-pc-windows-msvc.tar.gz",
        hash: sha256("8de841b1c6a3615a95f573ea20825d8b1f7f3c545a8dc6ebc5c1e0fcb0c1cf16"),
        archive: "tar.gz",
        executable: "bin/codex.exe",
      },
      "win32-arm64": {
        url: "https://github.com/openai/codex/releases/download/rust-v0.179.0/codex-package-aarch64-pc-windows-msvc.tar.gz",
        hash: sha256("0e5247554fdec87255c6c3d660e9f73ed5ed2d5728480d93fc808a7c3778ce6c"),
        archive: "tar.gz",
        executable: "bin/codex.exe",
      },
    },
  },
  cursor: {
    version: "2026.12.15-99da7c2",
    builds: {
      "darwin-arm64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/darwin/arm64/agent-cli-package.tar.gz",
        hash: sha256("d2b3a158776ff32817672cce28e516bf9a0d0e589c7ee37e93ff5c7cf6f1a9dd"),
        archive: "tar.gz",
        strip: 1,
        executable: "cursor-agent",
      },
      "darwin-x64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/darwin/x64/agent-cli-package.tar.gz",
        hash: sha256("9f156e3a6346ff072694acf1d8a9f8b11baca31f8a6d88fedbf1dd55377e2b21"),
        archive: "tar.gz",
        strip: 1,
        executable: "cursor-agent",
      },
      "linux-x64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/linux/x64/agent-cli-package.tar.gz",
        hash: sha256("af67770ce88e20bd9271acf9f72f2b734aa8a1b4d2d3b557691358ced1c46343"),
        archive: "tar.gz",
        strip: 1,
        executable: "cursor-agent",
      },
      "linux-arm64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/linux/arm64/agent-cli-package.tar.gz",
        hash: sha256("9a0046ecf1269b3f58e2254ac2329f2694e40c6ecc1829434597f0bf8bf37c3c"),
        archive: "tar.gz",
        strip: 1,
        executable: "cursor-agent",
      },
      "win32-x64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/windows/x64/agent-cli-package.zip",
        hash: sha256("da84f801731f98867a219aa98735f049268db689df1c160467e36dfa4e58ac85"),
        archive: "zip",
        strip: 1,
        executable: "node.exe",
        launch: ["index.js"],
      },
      "win32-arm64": {
        url: "https://downloads.cursor.com/lab/2026.12.15-99da7c2/windows/arm64/agent-cli-package.zip",
        hash: sha256("9bd9f126ed3b007a91163a289a192277493c70f925ad86f553408f382b101012"),
        archive: "zip",
        strip: 1,
        executable: "node.exe",
        launch: ["index.js"],
      },
    },
  },
  opencode: {
    version: "2.6.7",
    builds: {
      "darwin-arm64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-darwin-arm64.zip",
        hash: sha256("d9e33dc8611784f98bfdf290a43fa3cd08c6c3da81e241bea583fe09c728ce51"),
        archive: "zip",
        executable: "opencode",
      },
      "darwin-x64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-darwin-x64.zip",
        hash: sha256("b13e35a091aa5660a878ec47f572665c954259de610bdcbbe8377f2a6ee9350c"),
        archive: "zip",
        executable: "opencode",
      },
      "linux-x64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-linux-x64.tar.gz",
        hash: sha256("528ca8f31e1260ac12e3a1898227637fec5254fd0286f0b56dbe740b8ba87217"),
        archive: "tar.gz",
        executable: "opencode",
      },
      "linux-arm64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-linux-arm64.tar.gz",
        hash: sha256("0dfa90d9c80b232d017b6d14432306e47ed491eb9e99efdf2a8c2b4e261ee184"),
        archive: "tar.gz",
        executable: "opencode",
      },
      "linux-x64-musl": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-linux-x64-musl.tar.gz",
        hash: sha256("18c3cc58bf2b81da9722d435e7af45609d194b3a504dc2cbf5806785176451a6"),
        archive: "tar.gz",
        executable: "opencode",
      },
      "linux-arm64-musl": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-linux-arm64-musl.tar.gz",
        hash: sha256("5395ecbc685f6ead39d783c8fbb9cbdd0fbbd09b6435283e1ca7cb15f96074cc"),
        archive: "tar.gz",
        executable: "opencode",
      },
      "win32-x64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-windows-x64.zip",
        hash: sha256("f0714eb89b2dc8390b75f1a739f7ac6bd1a873b046db6673672dd9d8d939f1c2"),
        archive: "zip",
        executable: "opencode.exe",
      },
      "win32-arm64": {
        url: "https://github.com/anomalyco/opencode/releases/download/v2.6.7/opencode-windows-arm64.zip",
        hash: sha256("bef0125416678332c391f9ef3f806b4b83961350572017f8639c6ded2660c385"),
        archive: "zip",
        executable: "opencode.exe",
      },
    },
  },
  grok: {
    version: "1.0.116",
    builds: {
      "darwin-arm64": {
        url: "https://x.ai/cli/grok-1.0.116-macos-aarch64",
        hash: sha256("f9a61bb280d4f9995055986ff31d7f802fd4877d65fd4082e12a98c87d6e080f"),
        archive: "file",
        executable: "grok",
      },
      "darwin-x64": {
        url: "https://x.ai/cli/grok-1.0.116-macos-x86_64",
        hash: sha256("c45c677101be90cc6880560342a3bd8de07d7b4672ca94e06f07e08665d8c946"),
        archive: "file",
        executable: "grok",
      },
      "linux-x64": {
        url: "https://x.ai/cli/grok-1.0.116-linux-x86_64",
        hash: sha256("96b7d436d7405eb8b4da5ad5fd9f97c900b8d63175682aa41db119a5ec1c29c0"),
        archive: "file",
        executable: "grok",
      },
      "linux-arm64": {
        url: "https://x.ai/cli/grok-1.0.116-linux-aarch64",
        hash: sha256("a6ca2d0d93579b4f035037e791e0c2079929a4c905ce61a6fe037ce82636f07c"),
        archive: "file",
        executable: "grok",
      },
      "win32-x64": {
        url: "https://x.ai/cli/grok-1.0.116-windows-x86_64.exe",
        hash: sha256("e99f48bc783ee5e0e1f07bb8be2b2501b95f51a877d8b62f21669f4a05940310"),
        archive: "file",
        executable: "grok.exe",
      },
      "win32-arm64": {
        url: "https://x.ai/cli/grok-1.0.116-windows-aarch64.exe",
        hash: sha256("d58655e4ba7464e0ac7aaf5591c74fafefeb26be9c23dd0530cd2f190c34e086"),
        archive: "file",
        executable: "grok.exe",
      },
    },
  },
  antigravity: {
    version: "1.6.2",
    builds: {
      "darwin-arm64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/darwin-arm/cli_mac_arm64.tar.gz",
        hash: sha512("3acd4381990493ae9380b7870e76602c85d28abe00c6335b3b09be1aaf12dcbeb784ceddea4d2ad3c98f2a4b3c7eefccf0e880c9235a5aeec7b89ab643630ec0"),
        archive: "tar.gz",
        executable: "antigravity",
      },
      "darwin-x64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/darwin-x64/cli_mac_x64.tar.gz",
        hash: sha512("3029e5d36e14069fbdc615321125f59c0007de03c84c79d74c18807f0175c5d7eb78be74d90e2b3149bde07c2ebd683890212dc3bb2ba2234d5dbf84d5a1240c"),
        archive: "tar.gz",
        executable: "antigravity",
      },
      "linux-x64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/linux-x64/cli_linux_x64.tar.gz",
        hash: sha512("97ce6d696c04f8cc871a92097c043e0f9d092298963a7ec2af8d9b5f72d83dc2b62ebb067fbf2ab8d4d06bbabb91408504dbfd24f93f557fd39d40088cdae971"),
        archive: "tar.gz",
        executable: "antigravity",
      },
      "linux-arm64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/linux-arm/cli_linux_arm64.tar.gz",
        hash: sha512("5c5bdf9015fb5df32726e4e79d87ff19739288135281958f8c79291e2b14421283a454c3933600cc11dc0e4bc905bc62103d09df5b53046604afea968a35d05d"),
        archive: "tar.gz",
        executable: "antigravity",
      },
      "win32-x64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/windows-x64/cli_windows_x64.exe",
        hash: sha512("21c225dd4ffa6f7981768bc51deb5cb16dfb9a99487077776e4c52a67a0b5274ddc849c3e2fa99400a620a5122fed90e446c48ec9ec84004c42c6722668424f2"),
        archive: "file",
        executable: "agy.exe",
      },
      "win32-arm64": {
        url: "https://storage.googleapis.com/antigravity-public/antigravity-cli/1.6.2-5702762789470208/windows-arm/cli_windows_arm64.exe",
        hash: sha512("5c1ee602caa1e17c9053a7009135dc96d94e7309e93cad22710052f59975d7183c93e533906351ce40192a00a3c6c77d0feaff53114ebfd380939466b4e28039"),
        archive: "file",
        executable: "agy.exe",
      },
    },
  },
  devin: {
    version: "3000.18.2",
    builds: {
      "darwin-arm64": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-aarch64-apple-darwin.tar.gz",
        hash: sha256("3a2952389d27a556a68e197db58ecd4d1c642a660276ee3c32cb7fcdc0961b28"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
      "darwin-x64": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-x86_64-apple-darwin.tar.gz",
        hash: sha256("4a2551003cc6e6ea2f2952ee16629e4016855a684735cc9dfd8bc66c540b7459"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
      "linux-x64": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-x86_64-unknown-linux.tar.gz",
        hash: sha256("62ce560074330aee1276a6823c1793660f040e91ecd3b289fbf70f8bcc8fe8a4"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
      "linux-arm64": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-aarch64-unknown-linux.tar.gz",
        hash: sha256("e882c8fec54338cbb93cbe1c56e3d6c107c7c620d07f3f983ba7d3dc2990c2eb"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
      "linux-x64-musl": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-x86_64-unknown-linux.tar.gz",
        hash: sha256("62ce560074330aee1276a6823c1793660f040e91ecd3b289fbf70f8bcc8fe8a4"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
      "linux-arm64-musl": {
        url: "https://static.devin.ai/cli/3000.18.2/devin-3000.18.2-aarch64-unknown-linux.tar.gz",
        hash: sha256("e882c8fec54338cbb93cbe1c56e3d6c107c7c620d07f3f983ba7d3dc2990c2eb"),
        archive: "tar.gz",
        executable: "bin/devin",
      },
    },
  },
  // Git for Windows' portable build (github.com/git-for-windows/git releases, their sha256), on Windows only: Claude
  // Code's shell there is Git Bash.
  git: {
    version: "2.56.1",
    builds: {
      "win32-x64": {
        url: "https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.1/MinGit-2.56.1-64-bit.zip",
        hash: sha256("4a92850b6e917da4fd010669b614b55dccf5b0ec333a534cc4be4700dfefdafd"),
        archive: "zip",
        executable: "usr/bin/bash.exe",
        from: "usr/bin/sh.exe",
      },
      "win32-arm64": {
        url: "https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.1/MinGit-2.56.1-arm64.zip",
        hash: sha256("96571e442e90523a90e5fd8661b4c4e43bc192910f3c6db938816e6955b4cc8c"),
        archive: "zip",
        executable: "usr/bin/bash.exe",
        from: "usr/bin/sh.exe",
      },
    },
  },
};

/** This system's name in the pins (`darwin-arm64`, `linux-x64-musl`…); null: a system no CLI is pinned for. */
export function pinPlatformOf(platform: string, arch: string, musl: boolean): PinPlatform | null {
  const cpu = arch === "x64" || arch === "amd64" ? "x64" : arch === "arm64" || arch === "aarch64" ? "arm64" : null;
  if (!cpu) return null;
  if (platform === "darwin") return `darwin-${cpu}`;
  if (platform === "linux") return musl ? `linux-${cpu}-musl` : `linux-${cpu}`;
  if (platform === "win32") return `win32-${cpu}`;
  return null;
}

/** Whether `version` is newer than `than` (`2.1.325` over `2.1.308`); two that read the same are not. */
export const isNewerVersion = (version: string, than: string) =>
  cliVersionAtLeast(version, than) === true && cliVersionAtLeast(than, version) === false;

/** The person's own copy runs when it is at the pinned version or newer (a line with no version never does). */
export const ownCopyServes = (pin: CliPin, versionLine: string | null | undefined) =>
  cliVersionAtLeast(versionLine, pin.version) === true;

const HEX = { sha256: /^[0-9a-f]{64}$/, sha512: /^[0-9a-f]{128}$/ } as const;
const isObj = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);
const SAFE_PATH = /^(?!\/)(?!.*\.\.)[\w.@/-]{1,120}$/;

/**
 * A pin list as the runner takes it from the wire: https addresses only, a well-formed hash, a relative program path
 * with no `..`. A CLI or build that doesn't pass is left out; null when nothing does.
 */
export function parseCliPins(v: unknown): Partial<CliPins> | null {
  if (!isObj(v)) return null;
  const out: Partial<CliPins> = {};
  for (const cli of PIN_CLIS) {
    const pin = v[cli];
    if (!isObj(pin) || typeof pin.version !== "string" || !/^[\w.+-]{1,60}$/.test(pin.version)) continue;
    if (!isObj(pin.builds)) continue;
    const builds: CliPin["builds"] = {};
    for (const platform of PIN_PLATFORMS) {
      const b = pin.builds[platform];
      if (!isObj(b) || typeof b.url !== "string" || !b.url.startsWith("https://") || b.url.length > 500) continue;
      const hash = b.hash;
      if (!isObj(hash) || (hash.algorithm !== "sha256" && hash.algorithm !== "sha512")) continue;
      if (typeof hash.value !== "string" || !HEX[hash.algorithm].test(hash.value)) continue;
      if (b.archive !== "file" && b.archive !== "tar.gz" && b.archive !== "zip") continue;
      if (typeof b.executable !== "string" || !SAFE_PATH.test(b.executable)) continue;
      const strip = typeof b.strip === "number" && Number.isInteger(b.strip) && b.strip >= 0 && b.strip <= 3;
      const launch = b.launch;
      if (
        launch !== undefined &&
        !(
          Array.isArray(launch) &&
          launch.length <= 4 &&
          launch.every((f) => typeof f === "string" && SAFE_PATH.test(f))
        )
      ) {
        continue;
      }
      if (b.from !== undefined && (typeof b.from !== "string" || !SAFE_PATH.test(b.from))) continue;
      builds[platform] = {
        url: b.url,
        hash: { algorithm: hash.algorithm, value: hash.value },
        archive: b.archive,
        executable: b.executable,
        ...(strip ? { strip: b.strip as number } : {}),
        ...(Array.isArray(launch) && launch.length ? { launch: launch as string[] } : {}),
        ...(typeof b.from === "string" ? { from: b.from } : {}),
      };
    }
    if (Object.keys(builds).length) out[cli] = { version: pin.version, builds };
  }
  return Object.keys(out).length ? out : null;
}
