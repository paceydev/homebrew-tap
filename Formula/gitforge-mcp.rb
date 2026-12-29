class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.7"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.7/gitforge-mcp-0.2.7-aarch64-apple-darwin.zip"
      sha256 "54996721528253e053e56c13ed80c6dc16db82b348f263fbbbe4f2d660420757"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.7/gitforge-mcp-0.2.7-x86_64-apple-darwin.zip"
      sha256 "25b53f8257339ad324cb65e462bf41c265fc1099385412101958a42c04ef8970"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.7/gitforge-mcp-0.2.7-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "3cd95f2560c6b76a729239a21dd39721eafd92e721eaac975ef77f7984bccb7c"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.7/gitforge-mcp-0.2.7-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "ef8d0d8b330987ba666d3a93f0f57df77f5f464a452cef6e0ab39bb3b7b9bddd"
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
