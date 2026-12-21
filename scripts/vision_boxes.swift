// usage: vision_boxes <outdir> <image>...  -> <outdir>/<stem>.json : [{"t":text,"c":conf,"x":,"y":,"w":,"h":}] normalised, y from top
import Foundation; import Vision; import ImageIO
let out = CommandLine.arguments[1]
for path in CommandLine.arguments.dropFirst(2) {
    let url = URL(fileURLWithPath: path)
    let stem = url.deletingPathExtension().lastPathComponent
    let dst = URL(fileURLWithPath: out).appendingPathComponent(stem + ".json")
    if FileManager.default.fileExists(atPath: dst.path) { continue }
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { print("FAIL", stem); continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["la", "it-IT", "fr-FR"]
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: img).perform([req])
    var rows: [[String: Any]] = []
    for o in req.results ?? [] {
        guard let c = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        rows.append(["t": c.string, "c": c.confidence, "x": b.minX, "y": 1 - b.maxY, "w": b.width, "h": b.height])
    }
    let data = try! JSONSerialization.data(withJSONObject: rows)
    try! data.write(to: dst)
}
