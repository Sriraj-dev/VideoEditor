// Person cut-out masks with Apple Vision (built into macOS, no download).
// Build: swiftc -O person_cutout.swift -o ~/.cache/vedit-scratch/person_cutout
// Use:   person_cutout <frames_dir> <masks_dir>   (PNG frames in, same-name 8-bit masks out; white = person)
import Foundation
import Vision
import CoreImage
import AppKit
let a = CommandLine.arguments
let fm = FileManager.default
let files = try fm.contentsOfDirectory(atPath: a[1]).filter{$0.hasSuffix(".png")}.sorted()
let ctx = CIContext()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in files {
  let ci = CIImage(contentsOf: URL(fileURLWithPath: a[1] + "/" + f))!
  try VNImageRequestHandler(ciImage: ci).perform([req])
  var m = CIImage(cvPixelBuffer: req.results!.first!.pixelBuffer)
  m = m.transformed(by: CGAffineTransform(scaleX: ci.extent.width / m.extent.width, y: ci.extent.height / m.extent.height))
  let cg = ctx.createCGImage(m, from: ci.extent)!
  try NSBitmapImageRep(cgImage: cg).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[2] + "/" + f))
}
print(files.count)
