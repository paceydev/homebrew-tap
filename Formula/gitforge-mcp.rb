class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.2"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.2/gitforge-mcp-0.2.2-aarch64-apple-darwin.zip"
      sha256 "d5c9633767ccce17296fa39e780a5e8e74718069bf7d9d43408e8652db5c6fed"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.2/gitforge-mcp-0.2.2-x86_64-apple-darwin.zip"
      sha256 "c12e4de17fc2820edb9744dff19d7f7f86e5b995a09979a4c6c7aa03fa490846"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.2/gitforge-mcp-0.2.2-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "8781c4e6099f4274405b3a99c2a86318373b95618504fd3a659b823fa7e0159f"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.2/gitforge-mcp-0.2.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "2e3dd7e9626d752de48e13c5008e69aeb4c6fbeedeec4c92350a59a9e3937b30"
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
