class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.5"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.5/gitforge-mcp-0.2.5-aarch64-apple-darwin.zip"
      sha256 "6398b2812aa6919f3e670da96aef25586b3bb3bb80a10f561d079408fdcd7895"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.5/gitforge-mcp-0.2.5-x86_64-apple-darwin.zip"
      sha256 "305dc1d9159c716713c845de4ac661a5effb3dc44903af80dab6443c20935b3f"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.5/gitforge-mcp-0.2.5-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "07f1b0aaee26a2e08ce20ab0bd6398e3717336bc201f04f9e023d64d749fe5aa"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.5/gitforge-mcp-0.2.5-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "c0ced6242240b10666655dac89b6c18154ac2649dd18e7bb0f91e283e5228efd"
    end
  end

  def install
    bin.install "gitforge-mcp"
    if OS.linux?
      system HOMEBREW_PREFIX/"lib/ld.so", formula_opt_bin("patchelf")/"patchelf",
             "--set-rpath", "#{formula_opt_lib("gcc")}/gcc/current:#{HOMEBREW_PREFIX}/lib",
             bin/"gitforge-mcp"
    end
    doc.install "README.md" if File.exist?("README.md")
    doc.install "THIRD-PARTY-NOTICES.txt"
  end

  test do
    assert_equal "gitforge-mcp #{version}", shell_output("#{bin}/gitforge-mcp --version").strip
    assert_match "stdio", shell_output("#{bin}/gitforge-mcp --help")
    assert_equal (doc/"THIRD-PARTY-NOTICES.txt").read, shell_output("#{bin}/gitforge-mcp --licenses")
  end
end
