import React, { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileAudio, Loader2 } from 'lucide-react';
import axios from 'axios';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const UploadPage = () => {
  const navigate = useNavigate();
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState('');

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  }, []);

  const handleFileSelect = (file) => {
    const allowedTypes = ['audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/mp4', 'audio/x-m4a', 'audio/webm'];
    const allowedExtensions = ['.wav', '.mp3', '.m4a', '.mp4', '.mpeg', '.mpga', '.webm'];
    
    const fileExtension = file.name.toLowerCase().slice(file.name.lastIndexOf('.'));
    
    if (!allowedTypes.includes(file.type) && !allowedExtensions.includes(fileExtension)) {
      toast.error('Invalid file type. Please upload an audio file (.wav, .mp3, .m4a)');
      return;
    }
    
    if (file.size > 25 * 1024 * 1024) {
      toast.error('File size exceeds 25MB limit');
      return;
    }
    
    setSelectedFile(file);
    toast.success(`File selected: ${file.name}`);
  };

  const handleFileInput = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first');
      return;
    }

    setIsProcessing(true);
    setProgress(10);
    setStatusMessage('Uploading audio file...');

    try {
      const formData = new FormData();
      formData.append('audio', selectedFile);

      setProgress(30);
      setStatusMessage('Transcribing speech...');

      const response = await axios.post(`${API}/transcribe`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          setProgress(Math.min(percentCompleted, 50));
        },
      });

      setProgress(70);
      setStatusMessage('Detecting speakers...');

      await new Promise(resolve => setTimeout(resolve, 500));
      setProgress(85);
      setStatusMessage('Classifying roles...');

      await new Promise(resolve => setTimeout(resolve, 500));
      setProgress(95);
      setStatusMessage('Generating shorthand...');

      await new Promise(resolve => setTimeout(resolve, 500));
      setProgress(100);
      setStatusMessage('Complete!');

      toast.success('Transcription completed successfully!');
      
      // Navigate to results page with data
      navigate('/results', { state: { transcription: response.data } });

    } catch (error) {
      console.error('Upload failed:', error);
      toast.error(error.response?.data?.detail || 'Processing failed. Please try again.');
      setIsProcessing(false);
      setProgress(0);
      setStatusMessage('');
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="noise-texture" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-4xl md:text-5xl lg:text-6xl font-serif font-semibold tracking-tight mb-4">
            LexiScript
          </h1>
          <p className="text-base md:text-lg text-muted-foreground font-sans max-w-2xl mx-auto">
            Precision Legal Transcription & Stenography
          </p>
          <div className="mt-2 text-sm uppercase tracking-widest text-muted-foreground">
            AI-Powered Court & Parliamentary Documentation
          </div>
        </div>

        {/* Upload Card */}
        <Card className="max-w-3xl mx-auto p-8 md:p-12 shadow-md">
          <div
            data-testid="audio-dropzone"
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`
              border-2 border-dashed rounded-sm p-12 text-center transition-all duration-200
              ${
                isDragging
                  ? 'border-primary bg-muted/50'
                  : 'border-border hover:border-primary/50 hover:bg-muted/30'
              }
            `}
          >
            <div className="flex flex-col items-center gap-6">
              <div className="w-20 h-20 rounded-full bg-muted flex items-center justify-center">
                {selectedFile ? (
                  <FileAudio className="w-10 h-10 text-primary" />
                ) : (
                  <Upload className="w-10 h-10 text-muted-foreground" />
                )}
              </div>

              {selectedFile ? (
                <div className="space-y-2">
                  <p className="text-lg font-medium" data-testid="selected-filename">
                    {selectedFile.name}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                  </p>
                </div>
              ) : (
                <div className="space-y-3">
                  <h3 className="text-2xl font-serif font-medium">
                    Drop your audio file here
                  </h3>
                  <p className="text-sm text-muted-foreground">
                    or click to browse
                  </p>
                  <p className="text-xs text-muted-foreground">
                    Supports: WAV, MP3, M4A, MP4, WEBM (Max 25MB)
                  </p>
                </div>
              )}

              <input
                data-testid="audio-file-input"
                type="file"
                accept=".wav,.mp3,.m4a,.mp4,.mpeg,.mpga,.webm,audio/*"
                onChange={handleFileInput}
                className="hidden"
                id="file-input"
              />
              
              <label htmlFor="file-input">
                <Button
                  type="button"
                  variant="secondary"
                  className="cursor-pointer"
                  asChild
                >
                  <span data-testid="browse-files-button">Browse Files</span>
                </Button>
              </label>
            </div>
          </div>

          {/* Processing Status */}
          {isProcessing && (
            <div className="mt-8 space-y-4 animate-fade-in" data-testid="processing-status">
              <div className="flex items-center justify-center gap-3">
                <Loader2 className="w-5 h-5 animate-spin text-primary" />
                <p className="text-sm font-medium">{statusMessage}</p>
              </div>
              <Progress value={progress} className="h-2" data-testid="progress-bar" />
              <p className="text-center text-xs text-muted-foreground">
                {progress}% complete
              </p>
            </div>
          )}

          {/* Action Buttons */}
          {!isProcessing && selectedFile && (
            <div className="mt-8 flex gap-4 justify-center">
              <Button
                data-testid="clear-file-button"
                variant="outline"
                onClick={() => {
                  setSelectedFile(null);
                  toast.info('File cleared');
                }}
              >
                Clear
              </Button>
              <Button
                data-testid="process-audio-button"
                onClick={handleUpload}
                className="px-8"
              >
                Process Audio
              </Button>
            </div>
          )}
        </Card>

        {/* Features */}
        <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          <div className="text-center space-y-2">
            <div className="text-sm uppercase tracking-widest text-muted-foreground">
              Multi-Speaker
            </div>
            <p className="text-sm text-muted-foreground">
              Automatic speaker detection and role classification
            </p>
          </div>
          <div className="text-center space-y-2">
            <div className="text-sm uppercase tracking-widest text-muted-foreground">
              Multilingual
            </div>
            <p className="text-sm text-muted-foreground">
              Supports English, Hindi, and mixed conversations
            </p>
          </div>
          <div className="text-center space-y-2">
            <div className="text-sm uppercase tracking-widest text-muted-foreground">
              Shorthand
            </div>
            <p className="text-sm text-muted-foreground">
              Automatic Pitman and Gregg shorthand generation
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
