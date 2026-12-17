class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.4"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.4/gitforge-mcp-0.2.4-aarch64-apple-darwin.zip"
      sha256 "ad0169ed928ff15b12093abd877b763cca780930f028e57f691d04501425e70f"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.4/gitforge-mcp-0.2.4-x86_64-apple-darwin.zip"
      sha256 "9cb71599faaebd964060e01eb13404b523589e8875a35eab3637677dc045553c"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.4/gitforge-mcp-0.2.4-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "4015df0991052705911dc84f54fe22efe7cd7808bc9e72e0d01670962d5a89b6"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.4/gitforge-mcp-0.2.4-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "f2d5832016865188e0ae3e16726090ee4c4a1ce3199331e15d652a368f254c73"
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
  end

  test do
    assert_equal "gitforge-mcp #{version}", shell_output("#{bin}/gitforge-mcp --version").strip
    assert_match "stdio", shell_output("#{bin}/gitforge-mcp --help")
  end
end
