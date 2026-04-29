import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import '../theme/app_theme.dart';
import '../models/session.dart';
import 'notes_review_screen.dart';

class ProcessingScreen extends ConsumerStatefulWidget {
  final String sessionId;

  const ProcessingScreen({super.key, required this.sessionId});

  @override
  ConsumerState<ProcessingScreen> createState() => _ProcessingScreenState();
}

class _ProcessingScreenState extends ConsumerState<ProcessingScreen> {
  @override
  Widget build(BuildContext context) {
    // Listen to Firestore document for real-time updates
    return Scaffold(
      appBar: AppBar(
        title: const Text('Procesando Sesión'),
        automaticallyImplyLeading: false, // Prevent going back while processing
      ),
      body: StreamBuilder<DocumentSnapshot>(
        // TODO: Replace 'sessions' with your actual collection name
        stream: FirebaseFirestore.instance.collection('sessions').doc(widget.sessionId).snapshots(),
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator(color: AppTheme.primaryBlue));
          }

          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }

          if (!snapshot.hasData || !snapshot.data!.exists) {
            // While Firebase is not connected or no data, show placeholder
            return _buildProcessingUI('Esperando conexión...');
          }

          final data = snapshot.data!.data() as Map<String, dynamic>;
          final state = data['state'] as String? ?? 'uploaded';

          // Navigate automatically if state becomes 'review'
          if (state == 'review' || state == 'completed') {
            WidgetsBinding.instance.addPostFrameCallback((_) {
              Navigator.pushReplacement(
                context,
                MaterialPageRoute(
                  builder: (context) => NotesReviewScreen(sessionId: widget.sessionId),
                ),
              );
            });
          }

          String statusText = 'Procesando audio...';
          if (state == 'transcribing') statusText = 'Transcribiendo audio (Speechmatics)...';
          if (state == 'generating') statusText = 'Generando notas clínicas (Gemini)...';

          return _buildProcessingUI(statusText);
        },
      ),
    );
  }

  Widget _buildProcessingUI(String statusText) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const SizedBox(
              width: 80,
              height: 80,
              child: CircularProgressIndicator(
                strokeWidth: 6,
                valueColor: AlwaysStoppedAnimation<Color>(AppTheme.primaryBlue),
                backgroundColor: AppTheme.borderLight,
              ),
            ),
            const SizedBox(height: 32),
            Text(
              statusText,
              style: Theme.of(context).textTheme.titleLarge,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 16),
            Text(
              'Esto puede tomar unos momentos. No cierre la aplicación.',
              style: Theme.of(context).textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }
}
