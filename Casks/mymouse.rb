cask "mymouse" do
  version "0.3.6"
  sha256 "4b6cac19b1fd2cfc8fdc47ee4dd853b7802a6ccf6c8a05ad10f111c6dda7cbd4"

  url "https://github.com/punxch/MyApps/releases/download/mymouse-v0.3.6/mymouse-0.3.6-macos-universal.zip"
  name "MyMouse"
  desc "Share keyboard, mouse and clipboard between computers"
  homepage "https://github.com/punxch/MyApps/blob/main/docs/apps/mymouse.md"

  depends_on macos: :monterey

  app "MyMouse.app"
  binary "#{appdir}/MyMouse.app/Contents/Resources/mymouse"

  caveats <<~EOS
    This build uses an ad-hoc signature and is not notarized by Apple.
    Grant Accessibility and Input Monitoring permissions when setting up sharing.
    Disable login startup and quit MyMouse from the menu bar before uninstalling.
    Quit before upgrading, then reopen the app. User settings and pairing data are retained.
  EOS
end
