"use client";

import { ImagePlus, LoaderCircle, ScanLine } from "lucide-react";
import Image from "next/image";
import { useEffect, useRef, useState } from "react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ScanCorners } from "@/components/ui/scan-corners";

const imageTypes = ["image/jpeg", "image/png", "image/webp"];
const maxBytes = 10 * 1024 * 1024;

export interface ImageSelection {
  file: File;
  url: string;
}

interface ImageUploadProps {
  selection: ImageSelection | null;
  error: string | null;
  classifying: boolean;
  onChange: (selection: ImageSelection | null) => void;
  onError: (message: string) => void;
  onClassify: () => void;
}

export function ImageUpload({
  selection,
  error,
  classifying,
  onChange,
  onError,
  onClassify,
}: ImageUploadProps) {
  const fileInput = useRef<HTMLInputElement>(null);
  const dragDepth = useRef(0);
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    if (!selection) return;
    return () => URL.revokeObjectURL(selection.url);
  }, [selection]);

  function selectFile(file: File) {
    const supported = file.type
      ? imageTypes.includes(file.type)
      : /\.(jpe?g|png|webp)$/i.test(file.name);
    if (!supported) {
      onError("Choose a JPEG, PNG or WebP image.");
      return;
    }
    if (file.size === 0) {
      onError("Choose a nonempty image file.");
      return;
    }
    if (file.size > maxBytes) {
      onError("Choose an image 10 MB or smaller.");
      return;
    }
    onChange({ file, url: URL.createObjectURL(file) });
  }

  return (
    <Card className="panel upload-panel" aria-labelledby="upload-title">
      <CardHeader>
        <CardTitle><h2 id="upload-title" tabIndex={-1}>Food image</h2></CardTitle>
        <CardDescription>Choose a photograph with one dominant food item.</CardDescription>
      </CardHeader>
      <CardContent>
        <input
          ref={fileInput}
          type="file"
          accept={imageTypes.join(",")}
          aria-label="Food image file"
          hidden
          onChange={(event) => {
            const file = event.currentTarget.files?.[0];
            event.currentTarget.value = "";
            if (file) selectFile(file);
          }}
        />
        <div
          className="upload-drop-area"
          data-dragging={dragging}
          onDragEnter={(event) => {
            if (!event.dataTransfer.types.includes("Files")) return;
            event.preventDefault();
            dragDepth.current += 1;
            setDragging(true);
          }}
          onDragOver={(event) => {
            if (!event.dataTransfer.types.includes("Files")) return;
            event.preventDefault();
            event.dataTransfer.dropEffect = "copy";
          }}
          onDragLeave={() => {
            dragDepth.current = Math.max(0, dragDepth.current - 1);
            if (dragDepth.current === 0) setDragging(false);
          }}
          onDrop={(event) => {
            if (!event.dataTransfer.types.includes("Files")) return;
            event.preventDefault();
            dragDepth.current = 0;
            setDragging(false);
            const { files } = event.dataTransfer;
            if (files.length !== 1) {
              onError("Drop one food image at a time.");
              return;
            }
            selectFile(files[0]);
          }}
        >
          {selection ? (
            <div className="upload-preview" data-scanning={classifying || undefined}>
              <Image
                key={selection.url}
                src={selection.url}
                alt="Preview of the selected food image"
                fill
                unoptimized
                onError={() => {
                  onChange(null);
                  onError("That image could not be displayed. Choose another file.");
                }}
              />
              <ScanCorners />
            </div>
          ) : (
            <div className="upload-empty">
              <span className="icon-tile"><ImagePlus size={25} aria-hidden /></span>
              <p>Drop a food photo here</p>
              <Button type="button" onClick={() => fileInput.current?.click()} aria-describedby="image-formats">
                Choose image
              </Button>
              <p id="image-formats">JPEG, PNG or WebP up to 10 MB</p>
            </div>
          )}
        </div>
        {selection && (
          <div className="upload-actions">
            <p>{selection.file.name}</p>
            <div>
              <Button type="button" variant="outline" onClick={() => fileInput.current?.click()}>
                Replace image
              </Button>
              <Button type="button" variant="ghost" onClick={() => onChange(null)}>Remove</Button>
            </div>
          </div>
        )}
        <Button type="button" onClick={onClassify} disabled={!selection || classifying} className="classify-button">
          {classifying ? <LoaderCircle className="animate-spin" aria-hidden /> : <ScanLine aria-hidden />}
          {classifying ? "Analyzing photo…" : "Analyze Food"}
        </Button>
        {error && (
          <Alert className="upload-error" variant="destructive">
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
      </CardContent>
    </Card>
  );
}
