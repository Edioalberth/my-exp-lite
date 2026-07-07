import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { CvTextExtractionResult } from '../models/collaborator-cv.model';

@Injectable({ providedIn: 'root' })
export class CvImportService {
  private readonly http = inject(HttpClient);

  extractTextFromDocument(file: File): Promise<CvTextExtractionResult> {
    const formData = new FormData();
    formData.append('file', file, file.name);

    return firstValueFrom(this.http.post<CvTextExtractionResult>('/api/cv-import', formData));
  }
}
