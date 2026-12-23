import UIKit
import UIKit.UIGestureRecognizerSubclass

// A press on a view that has a context menu, told apart as the app's patch does it: React Native keeps the touch until
// UIKit takes the press for the menu, and from that very moment it is the menu's. RN-UP is a tap (a screen opens).

func now() -> Double { CACurrentMediaTime() }
func spin(_ s: Double) { let to = now() + s; while now() < to {} }

final class Say {
  static var down = 0.0
  static var row = ""
  static func it(_ what: String) {
    NSLog("[perf] %@ %@ %.0f", row, what, (now() - down) * 1000)
  }
}

/// React Native's own touch handler, as RCTSurfaceTouchHandler is written.
final class SurfaceTouch: UIGestureRecognizer, UIGestureRecognizerDelegate {
  init() {
    super.init(target: nil, action: nil)
    cancelsTouchesInView = false
    delaysTouchesBegan = false
    delaysTouchesEnded = false
    delegate = self
  }
  override func canPrevent(_ other: UIGestureRecognizer) -> Bool { false }
  override func canBePrevented(by other: UIGestureRecognizer) -> Bool {
    guard let mine = view, let theirs = other.view else { return true }
    return !theirs.isDescendant(of: mine)
  }
  func gestureRecognizer(_ g: UIGestureRecognizer, shouldRequireFailureOf other: UIGestureRecognizer) -> Bool {
    canBePrevented(by: other)
  }
  override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent) {
    super.touchesBegan(touches, with: event)
    held = true
    if let t = touches.first, let view {
      Say.down = t.timestamp
      var at = view.hitTest(t.location(in: view), with: nil)
      while let v = at, !(v is Row) { at = v.superview }
      Say.row = (at as? Row)?.name ?? "none"
      Say.it("DOWN")
    }
    state = .began
  }
  override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent) {
    super.touchesMoved(touches, with: event)
    state = .changed
  }
  override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent) {
    super.touchesEnded(touches, with: event)
    if let t = touches.first { Say.it(String(format: "RN-UP finger=%.0f", (t.timestamp - Say.down) * 1000)) }
    state = .ended
    held = false
  }
  override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent) {
    super.touchesCancelled(touches, with: event)
    Say.it("RN-CANCEL")
    state = .cancelled
    held = false
  }
  var held = false
  override func reset() {
    super.reset()
    // React Native tells JavaScript of a cancel here when nothing else did.
    if held { Say.it("RN-RESET"); held = false }
  }
}

/// Never recognizes anything. UIKit asks it whether it may be prevented the moment it takes the press for the menu.
final class MenuWatch: UIGestureRecognizer {
  var onMenu: (() -> Void)?
  var fingerLeft = false
  var said = Set<String>()
  override func canPrevent(_ other: UIGestureRecognizer) -> Bool { false }
  override func canBePrevented(by other: UIGestureRecognizer) -> Bool {
    let who = "\(type(of: other)) \(other.name ?? "-") \(other.state.rawValue) \(other.view === view ? "same" : "other")"
    if said.insert(who).inserted { Say.it("BY " + who) }
    if other.view === view, !(other is UIPanGestureRecognizer) { onMenu?() }
    return true
  }
  override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent) { fingerLeft = false; said = [] }
  override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent) {
    fingerLeft = touches.contains { $0.type == .direct }
    state = .failed
  }
  override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent) { state = .failed }
}

final class Row: UIView, UIContextMenuInteractionDelegate {
  let name: String
  let jam: (Row) -> Void
  let hasMenu: Bool
  let later: Bool
  let watch = MenuWatch(target: nil, action: nil)
  var asked = false
  var taken = false
  lazy var menu = UIContextMenuInteraction(delegate: self)

  init(_ name: String, color: UIColor, hasMenu: Bool = true, later: Bool = false, jam: @escaping (Row) -> Void) {
    self.name = name
    self.jam = jam
    self.hasMenu = hasMenu
    self.later = later
    super.init(frame: .zero)
    backgroundColor = color
    let label = UILabel(frame: CGRect(x: 16, y: 12, width: 300, height: 24))
    label.text = name
    addSubview(label)
    addInteraction(menu)
    watch.onMenu = { [weak self] in self?.menuTakesPress() }
    addGestureRecognizer(watch)
  }
  required init?(coder: NSCoder) { fatalError() }

  func menuTakesPress() {
    guard asked, !taken else { return }
    taken = true
    Say.it("TAKEN")
    if later { DispatchQueue.main.async { self.cancelReactNativeTouches() } } else { cancelReactNativeTouches() }
  }

  func cancelReactNativeTouches() {
    var at: UIView? = self
    while let v = at {
      if let touch = v.gestureRecognizers?.first(where: { $0 is SurfaceTouch }) {
        if touch.isEnabled { touch.isEnabled = false; touch.isEnabled = true }
        return
      }
      at = v.superview
    }
  }

  // The view's own word on the same press, only to be compared.
  override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) {
    super.touchesCancelled(touches, with: event)
    Say.it("VIEW-CANCEL")
  }

  func contextMenuInteraction(_ i: UIContextMenuInteraction, configurationForMenuAtLocation p: CGPoint) -> UIContextMenuConfiguration? {
    Say.it("CONFIG")
    guard hasMenu else { return nil }
    asked = true
    taken = false
    watch.fingerLeft = false
    jam(self)
    return UIContextMenuConfiguration(identifier: nil, previewProvider: {
      Say.it("PREVIEW")
      let peek = UIViewController()
      peek.view.backgroundColor = .systemTeal
      peek.preferredContentSize = CGSize(width: 370, height: 440)
      return peek
    }, actionProvider: { _ in
      UIMenu(title: "", children: (1...4).map { n in UIAction(title: "Item \(n)") { _ in } })
    })
  }
  func contextMenuInteraction(_ i: UIContextMenuInteraction, configuration: UIContextMenuConfiguration, highlightPreviewForItemWithIdentifier id: any NSCopying) -> UITargetedPreview? {
    Say.it("HIGHLIGHT")
    return nil
  }
  func contextMenuInteraction(_ i: UIContextMenuInteraction, configuration: UIContextMenuConfiguration, dismissalPreviewForItemWithIdentifier id: any NSCopying) -> UITargetedPreview? {
    Say.it("DISMISSAL")
    return nil
  }
  func contextMenuInteraction(_ i: UIContextMenuInteraction, willDisplayMenuFor c: UIContextMenuConfiguration, animator: UIContextMenuInteractionAnimating?) {
    Say.it("DISPLAY")
    asked = false
    if taken { return }
    if watch.fingerLeft {
      Say.it("DISMISS")
      DispatchQueue.main.async { i.dismissMenu() }
    } else {
      Say.it("CANCEL-LATE")
      cancelReactNativeTouches()
    }
  }
  func contextMenuInteraction(_ i: UIContextMenuInteraction, willEndFor c: UIContextMenuConfiguration, animator: UIContextMenuInteractionAnimating?) {
    Say.it("END")
    asked = false
    animator?.addCompletion { Say.it("GONE") }
  }
}

/// The row's swipe, as the app has it on a view over the row.
final class Swipe: UIView, UIGestureRecognizerDelegate {
  lazy var pan = UIPanGestureRecognizer(target: self, action: #selector(moved(_:)))
  override init(frame: CGRect) {
    super.init(frame: frame)
    pan.delegate = self
    addGestureRecognizer(pan)
  }
  required init?(coder: NSCoder) { fatalError() }
  override func gestureRecognizerShouldBegin(_ g: UIGestureRecognizer) -> Bool {
    let v = pan.velocity(in: self)
    return abs(v.x) > abs(v.y)
  }
  @objc func moved(_ g: UIPanGestureRecognizer) { if g.state == .began { Say.it("SWIPE") } }
}

final class List: UIScrollView, UIScrollViewDelegate {
  func scrollViewWillBeginDragging(_ s: UIScrollView) { Say.it("SCROLL") }
}

final class Screen: UIViewController {
  override func viewDidLoad() {
    view.backgroundColor = .systemBackground
    let list = List(frame: view.bounds)
    list.delegate = list
    list.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    list.delaysContentTouches = false
    list.contentSize = CGSize(width: view.bounds.width, height: 1600)
    list.contentInsetAdjustmentBehavior = .never
    view.addSubview(list)
    let after: (Double, Double) -> Void = { at, s in
      if at == 0 { DispatchQueue.main.async { spin(s) } } else { DispatchQueue.main.asyncAfter(deadline: .now() + at) { spin(s) } }
    }
    let rows: [Row] = [
      Row("calm", color: .systemGray5) { _ in },
      Row("jam150", color: .systemGray4) { _ in after(0, 0.15) },
      Row("jam400", color: .systemGray5) { _ in after(0, 0.4) },
      Row("steps", color: .systemGray4) { _ in for k in 0..<4 { after(0.02 + Double(k) * 0.17, 0.15) } },
      Row("late300", color: .systemGray5) { _ in after(0.12, 0.3) },
      Row("nomenu", color: .systemGray4, hasMenu: false) { _ in },
      Row("async", color: .systemGray5, later: true) { _ in after(0.12, 0.3) },
    ]
    for (n, row) in rows.enumerated() {
      let swipe = Swipe(frame: CGRect(x: 0, y: 120 + CGFloat(n) * 72, width: view.bounds.width, height: 72))
      row.frame = swipe.bounds
      swipe.addSubview(row)
      list.addSubview(swipe)
    }
    let touch = SurfaceTouch()
    view.addGestureRecognizer(touch)
  }
}

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {}

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
  var window: UIWindow?
  func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
    guard let scene = scene as? UIWindowScene else { return }
    let window = UIWindow(windowScene: scene)
    window.rootViewController = Screen()
    window.makeKeyAndVisible()
    self.window = window
    NSLog("[perf] ready %@", UIDevice.current.systemVersion)
  }
}
