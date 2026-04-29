import 'package:flutter/material.dart';
import '../theme/app_theme.dart';
import '../services/api_client.dart';
import 'patient_list_screen.dart';

class DeliveryScreen extends StatefulWidget {
  final String sessionId;

  const DeliveryScreen({super.key, required this.sessionId});

  @override
  State<DeliveryScreen> createState() => _DeliveryScreenState();
}

class _DeliveryScreenState extends State<DeliveryScreen> {
  bool _isSending = false;
  bool _isSuccess = false;

  void _sendDocuments() async {
    setState(() => _isSending = true);
    try {
      // In a real app, call apiClient.sendSession(widget.sessionId);
      await Future.delayed(const Duration(seconds: 2)); // Simulate API call
      setState(() {
        _isSending = false;
        _isSuccess = true;
      });
    } catch (e) {
      setState(() => _isSending = false);
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Error al enviar documentos')),
      );
    }
  }

  void _finish() {
    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(builder: (context) => const PatientListScreen()),
      (route) => false,
    );
  }

  @override
  Widget build(BuildContext context) {
    if (_isSuccess) {
      return Scaffold(
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(32.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 80,
                  height: 80,
                  decoration: const BoxDecoration(
                    color: AppTheme.successGreen,
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(Icons.check, color: Colors.white, size: 48),
                ),
                const SizedBox(height: 24),
                Text(
                  '¡Documentos Enviados!',
                  style: Theme.of(context).textTheme.titleLarge,
                ),
                const SizedBox(height: 8),
                Text(
                  'Las fichas clínicas y cartas han sido enviadas a los destinatarios configurados.',
                  style: Theme.of(context).textTheme.bodyMedium,
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 32),
                ElevatedButton(
                  onPressed: _finish,
                  child: const Text('Volver al Inicio'),
                ),
              ],
            ),
          ),
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Enviar Documentos'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Destinatarios',
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 16),
            Card(
              child: ListTile(
                leading: const Icon(Icons.email_outlined, color: AppTheme.primaryBlue),
                title: const Text('Paciente (Resumen y Cita)'),
                subtitle: const Text('maria.gonzalez@email.com'),
                trailing: const Icon(Icons.check_circle, color: AppTheme.successGreen),
              ),
            ),
            Card(
              child: ListTile(
                leading: const Icon(Icons.email_outlined, color: AppTheme.primaryBlue),
                title: const Text('Dr. Referente (SOAP y Carta)'),
                subtitle: const Text('dr.perez@clinica.com'),
                trailing: const Icon(Icons.check_circle, color: AppTheme.successGreen),
              ),
            ),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _isSending ? null : _sendDocuments,
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                ),
                child: _isSending
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2),
                      )
                    : const Text('Confirmar y Enviar'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
