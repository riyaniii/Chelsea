import Foundation

let bundleURL = Bundle.main.bundleURL
let resourcesFolder = bundleURL.appendingPathComponent("Contents/Resources")

FileManager.default.changeCurrentDirectoryPath(resourcesFolder.path)

let executablePath = resourcesFolder.appendingPathComponent("Chelsea").path

let arguments: [UnsafeMutablePointer<CChar>?] = [
    strdup("Chelsea"),
    nil,
]

execv(executablePath, arguments)
