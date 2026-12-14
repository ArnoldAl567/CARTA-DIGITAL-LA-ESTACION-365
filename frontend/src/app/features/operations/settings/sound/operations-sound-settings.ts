import { Component, inject } from '@angular/core';
import { OperationsSound } from './operations-sound';
@Component({ selector: 'app-operations-sound-settings', templateUrl: './operations-sound-settings.html', styles: 'svg { width: 20px; height: 20px; fill: none; stroke: currentColor; stroke-width: 1.7; }' })
export class OperationsSoundSettings {
  readonly audio = inject(OperationsSound);
}
