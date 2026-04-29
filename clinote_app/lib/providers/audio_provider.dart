import 'dart:io';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:record/record.dart';
import 'package:path_provider/path_provider.dart';

enum AudioRecordingState { idle, recording, paused, complete, uploading, error }

class AudioState {
  final AudioRecordingState state;
  final Duration duration;
  final File? recordedFile;
  final String? errorMessage;

  AudioState({
    this.state = AudioRecordingState.idle,
    this.duration = Duration.zero,
    this.recordedFile,
    this.errorMessage,
  });

  AudioState copyWith({
    AudioRecordingState? state,
    Duration? duration,
    File? recordedFile,
    String? errorMessage,
  }) {
    return AudioState(
      state: state ?? this.state,
      duration: duration ?? this.duration,
      recordedFile: recordedFile ?? this.recordedFile,
      errorMessage: errorMessage ?? this.errorMessage,
    );
  }
}

class AudioNotifier extends StateNotifier<AudioState> {
  final AudioRecorder _audioRecorder = AudioRecorder();
  
  AudioNotifier() : super(AudioState());

  Future<void> startRecording() async {
    try {
      if (await _audioRecorder.hasPermission()) {
        final directory = await getApplicationDocumentsDirectory();
        final path = '${directory.path}/clinote_session_${DateTime.now().millisecondsSinceEpoch}.m4a';
        
        await _audioRecorder.start(
          const RecordConfig(encoder: AudioEncoder.aacLc, bitRate: 128000),
          path: path,
        );

        state = state.copyWith(state: AudioRecordingState.recording, errorMessage: null);
      } else {
        state = state.copyWith(state: AudioRecordingState.error, errorMessage: 'Microphone permission denied');
      }
    } catch (e) {
      state = state.copyWith(state: AudioRecordingState.error, errorMessage: e.toString());
    }
  }

  Future<void> stopRecording() async {
    try {
      final path = await _audioRecorder.stop();
      if (path != null) {
        state = state.copyWith(
          state: AudioRecordingState.complete,
          recordedFile: File(path),
        );
      }
    } catch (e) {
      state = state.copyWith(state: AudioRecordingState.error, errorMessage: e.toString());
    }
  }

  void reset() {
    state = AudioState();
  }

  @override
  void dispose() {
    _audioRecorder.dispose();
    super.dispose();
  }
}

final audioProvider = StateNotifierProvider<AudioNotifier, AudioState>((ref) {
  return AudioNotifier();
});
