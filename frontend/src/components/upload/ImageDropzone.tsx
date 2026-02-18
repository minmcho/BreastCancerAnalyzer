import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { Upload } from "lucide-react";

interface ImageDropzoneProps {
  onFileSelected: (file: File) => void;
}

export default function ImageDropzone({ onFileSelected }: ImageDropzoneProps) {
  const [preview, setPreview] = useState<string | null>(null);

  const onDrop = useCallback(
    (files: File[]) => {
      const file = files[0];
      if (!file) return;

      const reader = new FileReader();
      reader.onload = () => setPreview(reader.result as string);
      reader.readAsDataURL(file);
      onFileSelected(file);
    },
    [onFileSelected]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".png", ".jpg", ".jpeg", ".tiff", ".tif"] },
    maxFiles: 1,
    maxSize: 100 * 1024 * 1024,
  });

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-colors ${
        isDragActive
          ? "border-brand-400 bg-brand-50"
          : "border-gray-200 hover:border-brand-300"
      }`}
    >
      <input {...getInputProps()} />
      {preview ? (
        <img
          src={preview}
          alt="Preview"
          className="max-h-64 mx-auto rounded-xl object-contain"
        />
      ) : (
        <div className="py-8">
          <Upload className="mx-auto text-gray-400 mb-3" size={40} />
          <p className="text-sm text-gray-500">
            Drag & drop a histopathology image or click to browse
          </p>
          <p className="text-xs text-gray-400 mt-1">PNG, JPG, TIFF up to 100MB</p>
        </div>
      )}
    </div>
  );
}
