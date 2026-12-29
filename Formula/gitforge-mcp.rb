class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.6"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.6/gitforge-mcp-0.2.6-aarch64-apple-darwin.zip"
      sha256 "1400f345c7268abfef306c49254782139580236d93452c8ebc398702b5c18d1a"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.6/gitforge-mcp-0.2.6-x86_64-apple-darwin.zip"
      sha256 "dfe8df1f0eb0b48d04ba7e9a90dfcb026d1d78e410459168d9b1d7ee245ae083"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.6/gitforge-mcp-0.2.6-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "d895e0ff94b741430fb10bfdacf0797cb1d5dc6e43ce99611c1388fc7067852a"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.6/gitforge-mcp-0.2.6-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "a5cd3e7f640fc572c29066f3fd1fb3dce103ca80acf2ff71abbddd20eb7fa37f"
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
