import React from 'react';
import { AlertCircle, ExternalLink, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

export const ErrorDisplay = ({ error, onRetry, onClear }) => {
  const getErrorInfo = (error) => {
    const status = error?.response?.status;
    const detail = error?.response?.data?.detail || error?.message || 'An error occurred';

    // Budget exceeded (402)
    if (status === 402 || detail.toLowerCase().includes('budget')) {
      return {
        title: 'API Budget Exceeded',
        message: 'Your Emergent LLM key has run out of credits.',
        type: 'budget',
        color: 'bg-orange-50 dark:bg-orange-950/30 border-orange-300',
        icon: '💳',
        solution: {
          title: 'How to Fix',
          steps: [
            'Go to Emergent Dashboard → Profile → Universal Key',
            'Click "Add Balance" and add $5-10',
            'Enable Auto Top-Up (recommended)',
            'Then retry your upload'
          ],
          link: 'https://app.emergent.sh/profile',
          linkText: 'Open Dashboard'
        }
      };
    }

    // Service error
    if (status === 502 || status === 503) {
      return {
        title: 'Service Temporarily Unavailable',
        message: 'Please wait a moment and try again.',
        type: 'service',
        color: 'bg-red-50 dark:bg-red-950/30 border-red-300',
        icon: '⚠️',
        solution: {
          title: 'What to Do',
          steps: [
            'Wait 30-60 seconds',
            'Try uploading again',
            'If problem persists, contact support'
          ]
        }
      };
    }

    // Generic error
    return {
      title: 'Processing Failed',
      message: detail,
      type: 'generic',
      color: 'bg-red-50 dark:bg-red-950/30 border-red-300',
      icon: '❌',
      solution: {
        title: 'Troubleshooting',
        steps: [
          'Check your audio file is valid (WAV, MP3, M4A)',
          'Ensure file size is under 25MB',
          'Try a different audio file',
          'Contact support if issue continues'
        ]
      }
    };
  };

  const errorInfo = getErrorInfo(error);

  return (
    <Card className={`p-6 border-2 ${errorInfo.color} animate-fade-in`}>
      <div className="flex items-start gap-4 mb-4">
        <div className="text-4xl">{errorInfo.icon}</div>
        <div className="flex-1">
          <h3 className="text-lg font-semibold mb-1">{errorInfo.title}</h3>
          <p className="text-sm text-muted-foreground">{errorInfo.message}</p>
        </div>
      </div>

      {errorInfo.solution && (
        <div className="bg-white/50 dark:bg-black/20 rounded-sm p-4 mb-4">
          <h4 className="font-medium mb-2 text-sm">{errorInfo.solution.title}</h4>
          <ol className="space-y-1.5 text-sm">
            {errorInfo.solution.steps.map((step, idx) => (
              <li key={idx} className="flex gap-2">
                <span className="font-medium">{idx + 1}.</span>
                <span>{step}</span>
              </li>
            ))}
          </ol>
          {errorInfo.solution.link && (
            <a
              href={errorInfo.solution.link}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 mt-3 px-4 py-2 bg-primary text-primary-foreground rounded-sm hover:bg-primary/90 text-sm font-medium transition-colors"
            >
              <ExternalLink className="w-4 h-4" />
              {errorInfo.solution.linkText}
            </a>
          )}
        </div>
      )}

      <div className="flex gap-3">
        {onRetry && (
          <Button onClick={onRetry} size="sm" className="gap-2">
            <RefreshCw className="w-4 h-4" />
            Retry Upload
          </Button>
        )}
        {onClear && (
          <Button variant="outline" size="sm" onClick={onClear}>
            Choose Different File
          </Button>
        )}
      </div>
    </Card>
  );
};
