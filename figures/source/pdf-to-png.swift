// pdf-to-png.swift: renders the first page of each PDF to a PNG beside it,
// at the given resolution (dots per inch), on a white background.
// Usage: swift pdf-to-png.swift <dpi> <file.pdf>...
import AppKit
import PDFKit

let arguments = CommandLine.arguments.dropFirst()
guard let dpi = arguments.first.flatMap(Double.init) else {
  FileHandle.standardError.write("usage: pdf-to-png.swift <dpi> <file.pdf>...\n".data(using: .utf8)!)
  exit(2)
}
for path in arguments.dropFirst() {
  guard let document = PDFDocument(url: URL(fileURLWithPath: path)), let page = document.page(at: 0) else {
    FileHandle.standardError.write("cannot read \(path)\n".data(using: .utf8)!)
    exit(1)
  }
  let bounds = page.bounds(for: .mediaBox)
  let scale = dpi / 72
  let width = Int((bounds.width * scale).rounded()), height = Int((bounds.height * scale).rounded())
  guard let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height, bitsPerSample: 8,
                                      samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                                      bytesPerRow: 0, bitsPerPixel: 0),
        let context = NSGraphicsContext(bitmapImageRep: bitmap) else { exit(1) }
  NSGraphicsContext.saveGraphicsState()
  NSGraphicsContext.current = context
  context.cgContext.setFillColor(NSColor.white.cgColor)
  context.cgContext.fill(CGRect(x: 0, y: 0, width: width, height: height))
  context.cgContext.scaleBy(x: scale, y: scale)
  page.draw(with: .mediaBox, to: context.cgContext)
  NSGraphicsContext.restoreGraphicsState()
  let png = bitmap.representation(using: .png, properties: [:])!
  try! png.write(to: URL(fileURLWithPath: String(path.dropLast(4)) + ".png"))
}
