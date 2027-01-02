cask "snorq" do
  version "0.3.4"
  sha256 "5c0171b831b5b3a63d731397d04780655d8b26365a75e55c10f60199823f8010"

  url "https://downloads.snorq.app/snorq/macos-arm64/#{version}/snorq-#{version}-arm64.dmg"
  name "Snorq"
  desc "Database client and command-line tool for PostgreSQL, MySQL, SQLite and more"
  homepage "https://snorq.app/"

  livecheck do
    url "https://downloads.snorq.app/snorq/macos-arm64/latest.json"
    strategy :json do |json|
      JSON.parse(json["signed"])["version"]
    end
  end

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :ventura

  app "Snorq.app"
  binary "#{appdir}/Snorq.app/Contents/MacOS/snorq"

  zap trash: [
    "~/Library/Application Support/app.snorq.Snorq",
    "~/Library/Caches/app.snorq.Snorq",
    "~/Library/Preferences/app.snorq.Snorq.plist",
  ]
end
