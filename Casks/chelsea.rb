cask "chelsea" do
  arch arm: "arm64", intel: "x86_64"

  version "0.3.0"
  sha256 :no_check

  url "https://github.com/riyaniii/Chelsea/releases/download/#{version}/Chelsea-#{version}-#{arch}.dmg"
  name "Chelsea"
  desc "A home for your shows"
  homepage "https://github.com/riyaniii/Chelsea"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: ">= :monterey"

  app "Chelsea.app"

  zap trash: [
    "~/.local/share/chelsea",
    "~/.cache/chelsea",
  ]

  caveats <<~EOS
    Chelsea is not signed by Apple. If macOS refuses to open it, install with:
      brew install --cask --no-quarantine chelsea
  EOS
end
