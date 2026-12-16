// Rendert eine Seite einer PDF als PNG (für die Sichtprüfung, wenn die PDF keinen Text hat).
// Aufruf: swift master/pdf-seite.swift datei.pdf seite(1-basiert) ziel.png
import Foundation
import PDFKit
import AppKit

let a = CommandLine.arguments
guard a.count > 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])),
      let nr = Int(a[2]), let seite = doc.page(at: nr - 1) else { print("Fehler: Aufruf oder PDF"); exit(1) }
let bild = seite.thumbnail(of: NSSize(width: 1200, height: 850), for: .mediaBox)
guard let tiff = bild.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
      let png = rep.representation(using: .png, properties: [:]) else { print("Fehler: Bild"); exit(1) }
try png.write(to: URL(fileURLWithPath: a[3]))
print(a[3])
