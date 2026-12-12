import AppKit
let a = CommandLine.arguments
let text = a[1], out = a[2], size = CGFloat(Double(a[3]) ?? 120)
let font = NSFont(name: "Arial Black", size: size) ?? NSFont.boldSystemFont(ofSize: size)
let shadow = NSShadow(); shadow.shadowColor = .black; shadow.shadowBlurRadius = 8; shadow.shadowOffset = NSSize(width: 4, height: -4)
let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: NSColor(red: 1, green: 0.15, blue: 0.2, alpha: 1), .strokeColor: NSColor.white, .strokeWidth: -4.0, .shadow: shadow]
let s = NSAttributedString(string: text, attributes: attrs)
let sz = s.size(); let W = Int(sz.width + 40), H = Int(sz.height + 40)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
s.draw(at: NSPoint(x: 20, y: 20))
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
