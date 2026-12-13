import Foundation
let pid = Int32(CommandLine.arguments[1])!
print("unix_s,thermal_state")
while kill(pid,0)==0 {
    let raw = ProcessInfo.processInfo.thermalState.rawValue
    print("\(Int(Date().timeIntervalSince1970)),\(raw)")
    fflush(stdout)
    Thread.sleep(forTimeInterval: 5)
}
