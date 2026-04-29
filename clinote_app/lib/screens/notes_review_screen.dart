import 'package:flutter/material.dart';
import '../theme/app_theme.dart';
import '../models/note.dart';
import '../services/api_client.dart';
import 'delivery_screen.dart';

class NotesReviewScreen extends StatefulWidget {
  final String sessionId;

  const NotesReviewScreen({super.key, required this.sessionId});

  @override
  State<NotesReviewScreen> createState() => _NotesReviewScreenState();
}

class _NotesReviewScreenState extends State<NotesReviewScreen> {
  List<Note> _notes = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadNotes();
  }

  Future<void> _loadNotes() async {
    try {
      final notes = await apiClient.getNotes(widget.sessionId);
      setState(() {
        _notes = notes;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      // Fallback dummy data for UI testing if API is unreachable
      setState(() {
        _notes = [
          Note(
            noteId: '1', sessionId: widget.sessionId, type: 'soap_notes', state: 'ready',
            content: 'S: Paciente refiere dolor en la zona lumbar.\nO: A la palpación presenta dolor moderado.\nA: Lumbalgia mecánica.\nP: Analgesia y reposo relativo.',
            version: 1, history: [], createdAt: '', updatedAt: ''
          ),
          Note(
            noteId: '2', sessionId: widget.sessionId, type: 'referral_letter', state: 'ready',
            content: 'Estimado colega,\nDerivo a paciente para evaluación por posible hernia...',
            version: 1, history: [], createdAt: '', updatedAt: ''
          ),
        ];
      });
    }
  }

  void _approveNote(Note note) async {
    // In real app: call apiClient.approveNote()
    setState(() {
      final index = _notes.indexWhere((n) => n.noteId == note.noteId);
      if (index != -1) {
        _notes[index] = Note(
          noteId: note.noteId, sessionId: note.sessionId, type: note.type,
          state: 'approved', content: note.content, version: note.version,
          history: note.history, createdAt: note.createdAt, updatedAt: note.updatedAt,
        );
      }
    });
  }

  void _sendSession() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => DeliveryScreen(sessionId: widget.sessionId)),
    );
  }

  @override
  Widget build(BuildContext context) {
    final allApproved = _notes.isNotEmpty && _notes.every((n) => n.state == 'approved');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Revisión de Notas'),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: _notes.length,
              itemBuilder: (context, index) {
                final note = _notes[index];
                final isApproved = note.state == 'approved';

                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16.0),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              note.type.toUpperCase().replaceAll('_', ' '),
                              style: Theme.of(context).textTheme.titleLarge?.copyWith(fontSize: 16),
                            ),
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                              decoration: BoxDecoration(
                                color: isApproved ? AppTheme.successGreen.withOpacity(0.1) : AppTheme.warningOrange.withOpacity(0.1),
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: Text(
                                isApproved ? 'Aprobada' : 'Pendiente',
                                style: TextStyle(
                                  color: isApproved ? AppTheme.successGreen : AppTheme.warningOrange,
                                  fontWeight: FontWeight.bold,
                                  fontSize: 12,
                                ),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: AppTheme.backgroundLight,
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(color: AppTheme.borderLight),
                          ),
                          child: Text(
                            note.content,
                            style: Theme.of(context).textTheme.bodyLarge,
                          ),
                        ),
                        const SizedBox(height: 12),
                        if (!isApproved)
                          Row(
                            mainAxisAlignment: MainAxisAlignment.end,
                            children: [
                              TextButton.icon(
                                onPressed: () {}, // Open edit modal
                                icon: const Icon(Icons.edit, size: 18),
                                label: const Text('Editar'),
                              ),
                              const SizedBox(width: 8),
                              ElevatedButton.icon(
                                onPressed: () => _approveNote(note),
                                icon: const Icon(Icons.check, size: 18),
                                label: const Text('Aprobar'),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: AppTheme.successGreen,
                                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                                ),
                              ),
                            ],
                          ),
                      ],
                    ),
                  ),
                );
              },
            ),
      bottomNavigationBar: allApproved ? SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(16.0),
          child: ElevatedButton(
            onPressed: _sendSession,
            child: const Text('Enviar Documentos'),
          ),
        ),
      ) : null,
    );
  }
}
