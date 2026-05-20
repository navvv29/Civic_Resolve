import { Component } from '@angular/core';
import { ImageAnalysisService } from '../services/image-analysis.service';
import { TextToSpeechService } from '../services/text-to-speech.service';
import { Complaint, ImageAnalysis } from '../models/complaint.model';

@Component({
  selector: 'app-complaint-form',
  templateUrl: './complaint-form.component.html',
  styleUrls: ['./complaint-form.component.css'],
})
export class ComplaintFormComponent {
  selectedLanguage = 'en';
  selectedImages: File[] = [];
  imageAnalysisResults: ImageAnalysis[] = [];
  isAnalyzingImages = false;
  complaint = {
    title: '',
    description: '',
    category: '',
    location: '',
  };

  supportedLanguages = [
    { code: 'en', name: 'English' },
    { code: 'es', name: 'Español' },
    { code: 'fr', name: 'Français' },
    { code: 'de', name: 'Deutsch' },
    { code: 'hi', name: 'हिन्दी' },
    { code: 'ar', name: 'العربية' },
    { code: 'zh', name: '中文' },
  ];

  categories = [
    'Sanitation',
    'Roads & Infrastructure',
    'Water Supply',
    'Electricity',
    'Health & Hygiene',
    'Other',
  ];

  constructor(
    private imageAnalysisService: ImageAnalysisService,
    private ttsService: TextToSpeechService
  ) {}

  onImageSelected(event: any): void {
    const files = event.target.files;
    this.selectedImages = Array.from(files);
  }

  async analyzeImages(): Promise<void> {
    if (this.selectedImages.length === 0) return;

    this.isAnalyzingImages = true;
    try {
      this.imageAnalysisResults =
        await this.imageAnalysisService.batchAnalyzeImages(this.selectedImages);
      console.log('Image analysis completed:', this.imageAnalysisResults);
    } catch (error) {
      console.error('Error analyzing images:', error);
    } finally {
      this.isAnalyzingImages = false;
    }
  }

  async convertDescriptionToSpeech(): Promise<void> {
    if (!this.complaint.description) {
      alert('Please enter a description first');
      return;
    }

    try {
      const audioBlob = await this.ttsService.convertComplaintToSpeech(
        this.complaint.description,
        this.selectedLanguage
      );
      await this.ttsService.downloadSpeech(
        audioBlob,
        `complaint-audio-${Date.now()}.mp3`
      );
    } catch (error) {
      console.error('Error converting to speech:', error);
    }
  }

  getHighestSeverity(): string {
    if (this.imageAnalysisResults.length === 0) return 'low';
    const severities = ['low', 'medium', 'high', 'critical'];
    const maxSeverity = Math.max(
      ...this.imageAnalysisResults.map(r => severities.indexOf(r.severity))
    );
    return severities[maxSeverity];
  }

  getSuggestedDepartments(): string[] {
    const departments = new Set<string>();
    this.imageAnalysisResults.forEach(result => {
      result.suggestedDepartments.forEach(dept => departments.add(dept));
    });
    return Array.from(departments);
  }

  async submitComplaint(): Promise<void> {
    // Implementation for submitting complaint
    console.log('Submitting complaint:', {
      ...this.complaint,
      language: this.selectedLanguage,
      imageAnalysis: this.imageAnalysisResults,
      priority: this.getHighestSeverity(),
      suggestedDepartments: this.getSuggestedDepartments(),
    });
  }
}
