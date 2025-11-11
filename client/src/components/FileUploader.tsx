import { useState, useRef, DragEvent } from "react";
import { Upload, File, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import { Progress } from "@/components/ui/progress";

interface FileUploaderProps {
  onUploadComplete?: () => void;
}

interface UploadedFile {
  name: string;
  size: number;
  type: string;
}

export default function FileUploader({ onUploadComplete }: FileUploaderProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { toast } = useToast();

  const allowedTypes = [
    '.xlsx', '.xls',           // Excel
    '.pdf',                     // PDF
    '.doc', '.docx',           // Word
    '.zip',                     // ZIP
    '.html', '.htm',           // HTML
    '.txt', '.csv', '.md'      // Text/CSV/Markdown
  ];

  const handleDragEnter = (e: DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = async (e: DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const droppedFiles = Array.from(e.dataTransfer.files);
    await processFiles(droppedFiles);
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = e.target.files;
    if (selectedFiles) {
      await processFiles(Array.from(selectedFiles));
    }
  };

  const processFiles = async (filesToProcess: File[]) => {
    const validFiles: UploadedFile[] = [];
    const invalidFiles: string[] = [];

    for (const file of filesToProcess) {
      const isValidType = allowedTypes.some(ext => file.name.toLowerCase().endsWith(ext));
      
      if (!isValidType) {
        invalidFiles.push(file.name);
        continue;
      }

      if (file.size > 50 * 1024 * 1024) { // 50MB limit
        toast({
          title: "File too large",
          description: `${file.name} exceeds 50MB limit`,
          variant: "destructive",
        });
        continue;
      }

      validFiles.push({
        name: file.name,
        size: file.size,
        type: file.type,
      });
    }

    if (invalidFiles.length > 0) {
      toast({
        title: "Invalid file types",
        description: `${invalidFiles.join(", ")} - Only Excel, PDF, Word, ZIP, HTML, and text files are supported`,
        variant: "destructive",
      });
    }

    if (validFiles.length > 0) {
      setFiles(prev => [...prev, ...validFiles]);
      await uploadFiles(filesToProcess.filter(f => 
        allowedTypes.some(ext => f.name.toLowerCase().endsWith(ext)) &&
        f.size <= 50 * 1024 * 1024
      ));
    }
  };

  const uploadFiles = async (filesToUpload: File[]) => {
    setIsUploading(true);
    setUploadProgress(0);

    try {
      const sessionId = sessionStorage.getItem("sessionId");
      const formData = new FormData();
      
      filesToUpload.forEach((file) => {
        formData.append("files", file);
      });

      const response = await fetch("/api/documents/upload-files", {
        method: "POST",
        headers: {
          "X-Session-Id": sessionId || "",
        },
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Upload failed");
      }

      const result = await response.json();

      setUploadProgress(100);
      
      toast({
        title: "Upload successful",
        description: `${result.count} file(s) uploaded and indexed`,
      });

      if (onUploadComplete) {
        onUploadComplete();
      }
    } catch (error) {
      toast({
        title: "Upload failed",
        description: "Failed to upload files. Please try again.",
        variant: "destructive",
      });
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  return (
    <div className="w-full max-w-2xl mx-auto p-6">
      <input
        ref={fileInputRef}
        type="file"
        multiple
        className="hidden"
        accept={allowedTypes.join(",")}
        onChange={handleFileSelect}
        data-testid="file-input-multi"
      />

      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
          isDragging ? "border-[#10A37F] bg-[#F7F7F8]" : "border-[#D1D1D1]"
        }`}
        onDragEnter={handleDragEnter}
        onDragOver={(e) => e.preventDefault()}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        data-testid="upload-dropzone"
      >
        <Upload className="mx-auto mb-4 text-[#10A37F]" size={48} />
        <p className="text-lg font-medium text-[#2F2F2F] mb-2">
          Drop files here or click to browse
        </p>
        <p className="text-sm text-[#8E8E8E]">
          Supports Excel, PDF, Word, ZIP, HTML, TXT, CSV, MD (max 50MB each)
        </p>
      </div>

      {isUploading && (
        <div className="mt-4">
          <Progress value={uploadProgress} className="w-full" />
          <p className="text-sm text-[#6B6B6B] mt-2 text-center">
            Uploading and indexing files...
          </p>
        </div>
      )}

      {files.length > 0 && (
        <div className="mt-6 space-y-2">
          <h3 className="text-sm font-medium text-[#2F2F2F] mb-3">
            Uploaded Files ({files.length})
          </h3>
          {files.map((file, index) => (
            <div
              key={index}
              className="flex items-center justify-between p-3 bg-[#F7F7F8] rounded-lg"
            >
              <div className="flex items-center gap-3 flex-1">
                <File size={20} className="text-[#10A37F]" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-[#2F2F2F] truncate">
                    {file.name}
                  </p>
                  <p className="text-xs text-[#8E8E8E]">
                    {(file.size / 1024).toFixed(2)} KB
                  </p>
                </div>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation();
                  removeFile(index);
                }}
                className="text-[#6B6B6B] hover:text-red-600"
              >
                <X size={16} />
              </Button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
