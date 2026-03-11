import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, Download, User, Clock, Languages, Scale, FileText } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { toast } from 'sonner';

export const ResultsPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [activeView, setActiveView] = useState('standard');
  
  const transcription = location.state?.transcription;

  if (!transcription) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center space-y-4">
          <p className="text-lg text-muted-foreground">No transcription data found</p>
          <Button onClick={() => navigate('/')}>Return to Upload</Button>
        </div>
      </div>
    );
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}m ${secs}s`;
  };

  const handleDownload = () => {
    const content = generateDownloadContent();
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `transcript_${transcription.id}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast.success('Transcript downloaded');
  };

  const generateDownloadContent = () => {
    let content = `LEXISCRIPT STENOGRAPHY TRANSCRIPT\n`;
    content += `${'='.repeat(60)}\n\n`;
    content += `Domain: ${transcription.detected_domain}\n`;
    content += `Language: ${transcription.detected_language}\n`;
    content += `Duration: ${formatDuration(transcription.audio_duration)}\n`;
    content += `Date: ${new Date(transcription.created_at).toLocaleString()}\n\n`;
    content += `${'='.repeat(60)}\n\n`;

    transcription.transcript.forEach((segment, index) => {
      content += `${segment.speaker_id} (${segment.role})\n`;
      content += `[${formatTime(segment.start_time)} - ${formatTime(segment.end_time)}]\n`;
      content += `${segment.text}\n\n`;
      
      if (activeView === 'pitman') {
        content += `Pitman: ${segment.shorthand?.pitman || ''}\n\n`;
      } else if (activeView === 'gregg') {
        content += `Gregg: ${segment.shorthand?.gregg || ''}\n\n`;
      }
      
      content += `${'-'.repeat(60)}\n\n`;
    });

    return content;
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="noise-texture" />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8 space-y-6">
          <Button
            data-testid="back-to-upload-button"
            variant="ghost"
            onClick={() => navigate('/')}
            className="gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            New Transcription
          </Button>

          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-3xl md:text-4xl font-serif font-semibold tracking-tight mb-2">
                Transcription Results
              </h1>
              <p className="text-sm text-muted-foreground">
                ID: {transcription.id}
              </p>
            </div>
            <Button
              data-testid="download-transcript-button"
              onClick={handleDownload}
              className="gap-2"
            >
              <Download className="w-4 h-4" />
              Download
            </Button>
          </div>
        </div>

        {/* Metadata Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <Card className="p-4" data-testid="domain-card">
            <div className="flex items-center gap-3">
              <Scale className="w-5 h-5 text-muted-foreground" />
              <div>
                <div className="text-xs uppercase tracking-widest text-muted-foreground mb-1">
                  Domain
                </div>
                <div className="text-sm font-medium">{transcription.detected_domain}</div>
              </div>
            </div>
          </Card>

          <Card className="p-4" data-testid="language-card">
            <div className="flex items-center gap-3">
              <Languages className="w-5 h-5 text-muted-foreground" />
              <div>
                <div className="text-xs uppercase tracking-widest text-muted-foreground mb-1">
                  Language
                </div>
                <div className="text-sm font-medium capitalize">{transcription.detected_language}</div>
              </div>
            </div>
          </Card>

          <Card className="p-4" data-testid="speakers-card">
            <div className="flex items-center gap-3">
              <User className="w-5 h-5 text-muted-foreground" />
              <div>
                <div className="text-xs uppercase tracking-widest text-muted-foreground mb-1">
                  Speakers
                </div>
                <div className="text-sm font-medium">
                  {new Set(transcription.transcript.map(s => s.speaker_id)).size} Detected
                </div>
              </div>
            </div>
          </Card>

          <Card className="p-4" data-testid="duration-card">
            <div className="flex items-center gap-3">
              <Clock className="w-5 h-5 text-muted-foreground" />
              <div>
                <div className="text-xs uppercase tracking-widest text-muted-foreground mb-1">
                  Duration
                </div>
                <div className="text-sm font-medium">
                  {formatDuration(transcription.audio_duration)}
                </div>
              </div>
            </div>
          </Card>
        </div>

        {/* Transcript Content */}
        <Card className="p-6 md:p-8" data-testid="transcript-container">
          <div className="mb-6">
            <Tabs value={activeView} onValueChange={setActiveView} className="w-full">
              <TabsList className="grid w-full max-w-md grid-cols-3">
                <TabsTrigger value="standard" data-testid="tab-standard">Standard</TabsTrigger>
                <TabsTrigger value="pitman" data-testid="tab-pitman">Pitman</TabsTrigger>
                <TabsTrigger value="gregg" data-testid="tab-gregg">Gregg</TabsTrigger>
              </TabsList>
            </Tabs>
          </div>

          <div className="space-y-6" data-testid="transcript-segments">
            {transcription.format_style === 'script' ? (
              // Script format for Courtroom/Parliamentary
              <div className="bg-card border border-border rounded-sm p-8">
                <div className="space-y-8">
                  {transcription.transcript.map((segment, index) => (
                    <div key={index} data-testid={`transcript-segment-${index}`} className="space-y-2">
                      {/* Speaker name in UPPERCASE like movie scripts */}
                      <div className="font-bold text-base uppercase tracking-wide">
                        {segment.speaker_label}
                      </div>
                      
                      {/* Dialogue */}
                      {activeView === 'standard' && (
                        <div className="text-base leading-relaxed pl-4 border-l-2 border-muted">
                          {segment.text}
                        </div>
                      )}
                      
                      {activeView === 'pitman' && (
                        <div className="pl-4">
                          {segment.shorthand?.pitman?.includes('Visual representation:') ? (
                            <div className="space-y-2">
                              <a
                                href={segment.shorthand.pitman.split('Visual representation: ')[1]}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center gap-2 px-3 py-1.5 text-sm bg-primary text-primary-foreground rounded-sm hover:bg-primary/90"
                                data-testid="pitman-visual-link"
                              >
                                View Pitman Shorthand →
                              </a>
                            </div>
                          ) : (
                            <div className="text-sm font-mono text-primary">{segment.shorthand?.pitman}</div>
                          )}
                        </div>
                      )}
                      
                      {activeView === 'gregg' && (
                        <div className="text-base font-mono leading-relaxed pl-4 border-l-2 border-primary text-primary">
                          {segment.shorthand?.gregg || 'N/A'}
                        </div>
                      )}
                      
                      {/* Timestamp */}
                      <div className="text-xs text-muted-foreground pl-4">
                        [{formatTime(segment.start_time)} - {formatTime(segment.end_time)}]
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              // Standard format with cards
              transcription.transcript.map((segment, index) => (
                <div
                  key={index}
                  data-testid={`transcript-segment-${index}`}
                  className="transcript-segment p-6 border border-border rounded-sm"
                >
                  {/* Speaker Info */}
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-full bg-muted flex items-center justify-center">
                        <User className="w-5 h-5 text-muted-foreground" />
                      </div>
                      <div>
                        <div className="font-medium text-sm">{segment.speaker_label || segment.speaker_id}</div>
                        <Badge variant="outline" className="mt-1">
                          {segment.role}
                        </Badge>
                      </div>
                    </div>
                    <div className="text-xs text-muted-foreground font-mono">
                      {formatTime(segment.start_time)} - {formatTime(segment.end_time)}
                    </div>
                  </div>

                  <Separator className="mb-4" />

                  {/* Text Content */}
                  {activeView === 'standard' && (
                    <div className="text-lg font-mono leading-loose text-foreground" data-testid="segment-text">
                      {segment.text}
                    </div>
                  )}

                  {activeView === 'pitman' && (
                    <div className="space-y-3">
                      <div className="text-sm text-muted-foreground">Original:</div>
                      <div className="text-base leading-relaxed text-foreground/70">
                        {segment.text}
                      </div>
                      <div className="text-sm text-muted-foreground mt-4">Pitman Shorthand:</div>
                      {segment.shorthand?.pitman?.includes('Visual representation:') ? (
                        <div className="space-y-2">
                          <a
                            href={segment.shorthand.pitman.split('Visual representation: ')[1]}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-2 px-4 py-2 bg-primary text-primary-foreground rounded-sm hover:bg-primary/90 transition-colors"
                            data-testid="pitman-visual-link"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                            </svg>
                            View Actual Pitman Shorthand
                          </a>
                          <iframe
                            src={segment.shorthand.pitman.split('Visual representation: ')[1]}
                            className="w-full h-48 border border-border rounded-sm mt-2"
                            title="Pitman Shorthand Visual"
                          />
                        </div>
                      ) : (
                        <div className="text-lg font-mono leading-loose text-primary font-medium" data-testid="segment-pitman">
                          {segment.shorthand?.pitman || 'N/A'}
                        </div>
                      )}
                    </div>
                  )}

                  {activeView === 'gregg' && (
                    <div className="space-y-3">
                      <div className="text-sm text-muted-foreground">Original:</div>
                      <div className="text-base leading-relaxed text-foreground/70">
                        {segment.text}
                      </div>
                      <div className="text-sm text-muted-foreground mt-4">Gregg Shorthand:</div>
                      <div className="text-xl font-mono leading-loose text-primary font-semibold" data-testid="segment-gregg">
                        {segment.shorthand?.gregg || 'N/A'}
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
