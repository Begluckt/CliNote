import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../theme/app_theme.dart';
import '../models/patient.dart';
import '../services/api_client.dart';
import '../providers/session_provider.dart';
import 'session_record_screen.dart';

class PatientListScreen extends ConsumerStatefulWidget {
  const PatientListScreen({super.key});

  @override
  ConsumerState<PatientListScreen> createState() => _PatientListScreenState();
}

class _PatientListScreenState extends ConsumerState<PatientListScreen> {
  List<Patient> _patients = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadPatients();
  }

  Future<void> _loadPatients() async {
    try {
      final patients = await apiClient.getPatients();
      setState(() {
        _patients = patients;
        _isLoading = false;
      });
    } catch (e) {
      setState(() => _isLoading = false);
      // For demo purposes, let's load dummy data if API is down
      setState(() {
        _patients = [
          Patient(
            patientId: '1', fullName: 'María González', dob: '1985-04-12', 
            sessionCount: 3, isActive: true, createdAt: '', updatedAt: ''
          ),
          Patient(
            patientId: '2', fullName: 'Carlos Pérez', dob: '1970-11-05', 
            sessionCount: 1, isActive: true, createdAt: '', updatedAt: ''
          ),
        ];
      });
    }
  }

  void _startSession(Patient patient) async {
    // Navigate to recording screen immediately
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) => SessionRecordScreen(patient: patient),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Pacientes'),
        actions: [
          IconButton(icon: const Icon(Icons.add), onPressed: () {}),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: _patients.length,
              itemBuilder: (context, index) {
                final patient = _patients[index];
                return Card(
                  child: ListTile(
                    contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
                    leading: CircleAvatar(
                      backgroundColor: AppTheme.primaryBlue.withOpacity(0.1),
                      child: Text(
                        patient.fullName.substring(0, 1),
                        style: const TextStyle(color: AppTheme.primaryBlue, fontWeight: FontWeight.bold),
                      ),
                    ),
                    title: Text(patient.fullName, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontSize: 16)),
                    subtitle: Text('Sesiones: ${patient.sessionCount}'),
                    trailing: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                      ),
                      onPressed: () => _startSession(patient),
                      child: const Text('Nueva Sesión'),
                    ),
                  ),
                );
              },
            ),
    );
  }
}
