import XCTest

/// Touches the app on the Simulator as a person would, one command at a time: walk.py writes `cmd.json`, this does it
/// and answers in `ans.json`. The touches go through the system's own screen, whose app is always still, so an animation
/// of the app never holds them back.
final class Walk: XCTestCase {
  private var said: [String] = []

  /// What went wrong is the answer's, and never the end of the walk.
  override func record(_ issue: XCTIssue) {
    said.append(issue.compactDescription)
  }

  private func num(_ c: [String: Any], _ key: String, _ fallback: Double = 0) -> Double {
    (c[key] as? NSNumber)?.doubleValue ?? fallback
  }

  @MainActor
  private func point(_ host: XCUIApplication, _ c: [String: Any], _ x: String, _ y: String) -> XCUICoordinate {
    host.coordinate(withNormalizedOffset: CGVector(dx: 0, dy: 0))
      .withOffset(CGVector(dx: num(c, x), dy: num(c, y)))
  }

  @MainActor
  private func element(_ host: XCUIApplication, _ c: [String: Any]) -> XCUIElement? {
    let label = c["label"] as? String ?? ""
    let how = c["how"] as? String ?? "in"
    let format = how == "is" ? "label == %@" : how == "start" ? "label BEGINSWITH %@" : "label CONTAINS %@"
    let found = host.descendants(matching: .any).matching(NSPredicate(format: format, label))
    let one = found.element(boundBy: (c["index"] as? NSNumber)?.intValue ?? 0)
    return one.waitForExistence(timeout: num(c, "wait", 3)) ? one : nil
  }

  @MainActor
  func testWalk() throws {
    continueAfterFailure = true
    let env = ProcessInfo.processInfo.environment
    let app = XCUIApplication(bundleIdentifier: env["WALK_APP"] ?? "chat.agentes.app")
    let board = XCUIApplication(bundleIdentifier: "com.apple.springboard")
    let dir = URL(fileURLWithPath: env["WALK_DIR"] ?? "/tmp/walk")
    let asked = dir.appendingPathComponent("cmd.json")
    let answer = dir.appendingPathComponent("ans.json")
    try Data("ready".utf8).write(to: dir.appendingPathComponent("ready"))
    var last = 0
    while true {
      guard let data = try? Data(contentsOf: asked),
        let c = (try? JSONSerialization.jsonObject(with: data)) as? [String: Any],
        let n = (c["n"] as? NSNumber)?.intValue, n != last
      else {
        RunLoop.current.run(until: Date().addingTimeInterval(0.03))
        continue
      }
      last = n
      said = []
      let host = (c["via"] as? String) == "app" ? app : board
      let to = URL(fileURLWithPath: c["to"] as? String ?? "/dev/null")
      var out: [String: Any] = ["n": n, "began": Date().timeIntervalSince1970]
      switch c["op"] as? String ?? "" {
      case "tap": point(host, c, "x", "y").tap()
      case "hold": point(host, c, "x", "y").press(forDuration: num(c, "s", 0.8))
      case "drag":
        point(host, c, "x0", "y0").press(
          forDuration: num(c, "before", 0.04), thenDragTo: point(host, c, "x1", "y1"),
          withVelocity: XCUIGestureVelocity(rawValue: CGFloat(num(c, "speed", 900))),
          thenHoldForDuration: num(c, "after", 0))
      case "find":
        if let one = element((c["of"] as? String) == "board" ? board : app, c) {
          let f = one.frame
          let four = [f.minX, f.minY, f.width, f.height].map { Double($0) }
          if four.allSatisfy({ $0.isFinite }) { out["at"] = four }
          out["label"] = one.label
        }
      case "type": app.typeText(c["text"] as? String ?? "")
      case "shot": try? XCUIScreen.main.screenshot().pngRepresentation.write(to: to)
      case "tree":
        let tree = ((c["of"] as? String) == "board" ? board : app).debugDescription
        try? Data(tree.utf8).write(to: to)
      case "home": XCUIDevice.shared.press(.home)
      case "end": return
      default: said.append("no such op")
      }
      out["ended"] = Date().timeIntervalSince1970
      if !said.isEmpty { out["said"] = said }
      let whole = try JSONSerialization.data(withJSONObject: out)
      try whole.write(to: answer, options: .atomic)
    }
  }
}
