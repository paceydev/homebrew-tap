class GitforgeMcp < Formula
  desc "Forge-aware MCP tools for CI, pull requests and repository settings"
  homepage "https://github.com/paceydev/gitforge-mcp"
  version "0.2.3"
  license any_of: ["MIT", "Apache-2.0"]

  on_macos do
    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.3/gitforge-mcp-0.2.3-aarch64-apple-darwin.zip"
      sha256 "324fdb87eefe6f603c99c16bd5877cc6cb1057b9846d29ed5f806ea0fc138e0e"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.3/gitforge-mcp-0.2.3-x86_64-apple-darwin.zip"
      sha256 "d15c1e32b3d03aa0f478898b3301eac2731ed0aea45f895d617d87862d21a349"
    end
  end

  on_linux do
    depends_on "patchelf" => :build
    depends_on "gcc"

    on_arm do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.3/gitforge-mcp-0.2.3-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "844b055b74ead46fe92303a049b60bad88ad2a0e038eecd598a8eef5569a861b"
    end
    on_intel do
      url "https://github.com/paceydev/gitforge-mcp/releases/download/v0.2.3/gitforge-mcp-0.2.3-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "038d39f5666273c9bf25ad274a5effbb191b7c6f18b33cd084621d9920a841e3"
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
