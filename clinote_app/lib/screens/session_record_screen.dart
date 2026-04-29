import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../theme/app_theme.dart';
import '../models/patient.dart';
import '../providers/audio_provider.dart';
import '../providers/session_provider.dart';

class SessionRecordScreen extends ConsumerStatefulWidget {
  final Patient patient;

  const SessionRecordScreen({super.key, required this.patient});

  @override
  ConsumerState<SessionRecordScreen> createState() => _SessionRecordScreenState();
}

class _SessionRecordScreenState extends ConsumerState<SessionRecordScreen> with SingleTickerProviderStateMixin {
  late AnimationController _pulseController;
  late Animation<double> _pulseAnimation;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1500),
    );
    _pulseAnimation = Tween<double>(begin: 1.0, end: 1.2).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeInOut),
    );
  }

  @override
  void dispose() {
    _pulseController.dispose();
    super.dispose();
  }

  void _toggleRecording(AudioState audioState) {
    if (audioState.state == AudioRecordingState.recording) {
      _pulseController.stop();
      ref.read(audioProvider.notifier).stopRecording();
      // Handle navigation to processing screen
    } else {
      _pulseController.repeat(reverse: true);
      ref.read(audioProvider.notifier).startRecording();
    }
  }

  @override
  Widget build(BuildContext context) {
    final audioState = ref.watch(audioProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Nueva Sesión'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            // Patient Info Card
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16.0),
                child: Row(
                  children: [
                    CircleAvatar(
                      radius: 28,
                      backgroundColor: AppTheme.primaryBlue.withOpacity(0.1),
                      child: Text(
                        widget.patient.fullName.substring(0, 1),
                        style: const TextStyle(fontSize: 24, color: AppTheme.primaryBlue, fontWeight: FontWeight.bold),
                      ),
                    ),
                    const SizedBox(width: 16),
                    Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(widget.patient.fullName, style: Theme.of(context).textTheme.titleLarge),
                        const SizedBox(height: 4),
                        Text('Fecha de Nac: ${widget.patient.dob}', style: Theme.of(context).textTheme.bodyMedium),
                      ],
                    ),
                  ],
                ),
              ),
            ),
            const Spacer(),
            
            // Recording UI
            Text(
              audioState.state == AudioRecordingState.recording ? 'Grabando Sesión...' : 'Listo para Grabar',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 8),
            Text(
              'Asegúrese de hablar claro',
              style: Theme.of(context).textTheme.bodyMedium,
            ),
            const SizedBox(height: 48),

            // Record Button with Pulse
            GestureDetector(
              onTap: () => _toggleRecording(audioState),
              child: AnimatedBuilder(
                animation: _pulseAnimation,
                builder: (context, child) {
                  return Transform.scale(
                    scale: audioState.state == AudioRecordingState.recording ? _pulseAnimation.value : 1.0,
                    child: Container(
                      width: 120,
                      height: 120,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: audioState.state == AudioRecordingState.recording 
                            ? AppTheme.dangerRed 
                            : AppTheme.primaryBlue,
                        boxShadow: [
                          if (audioState.state == AudioRecordingState.recording)
                            BoxShadow(
                              color: AppTheme.dangerRed.withOpacity(0.4),
                              blurRadius: 20 * _pulseAnimation.value,
                              spreadRadius: 10 * _pulseAnimation.value,
                            )
                        ],
                      ),
                      child: Icon(
                        audioState.state == AudioRecordingState.recording ? Icons.stop : Icons.mic,
                        color: Colors.white,
                        size: 48,
                      ),
                    ),
                  );
                },
              ),
            ),
            const Spacer(),
          ],
        ),
      ),
    );
  }
}
