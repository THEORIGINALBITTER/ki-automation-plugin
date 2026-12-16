// Gibt Seitenzahl, Seitengrößen (pt) und Text einer PDF als JSON aus. Nutzt PDFKit (macOS).
// Aufruf: swift master/pdf-info.swift datei.pdf
import Foundation
import PDFKit

guard CommandLine.arguments.count > 1, let doc = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])) else {
    print("{\"fehler\": \"PDF kann nicht gelesen werden\"}")
    exit(1)
}
var seiten: [[String: Any]] = []
for i in 0..<doc.pageCount {
    guard let p = doc.page(at: i) else { continue }
    let r = p.bounds(for: .mediaBox)
    // Drehung beachten: 90/270 Grad tauscht Breite und Höhe
    let gedreht = p.rotation % 180 != 0
    seiten.append([
        "breite": Double(gedreht ? r.height : r.width),
        "hoehe": Double(gedreht ? r.width : r.height),
        "text": p.string ?? "",
    ])
}
let daten = try JSONSerialization.data(withJSONObject: ["seiten": seiten], options: [])
print(String(data: daten, encoding: .utf8)!)
