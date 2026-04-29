import 'dart:io';
import 'package:dio/dio.dart';
import '../models/patient.dart';
import '../models/session.dart';
import '../models/note.dart';

class ApiClient {
  static const String _baseUrl = 'http://10.0.2.2:8000/v1'; // Default for Android emulator to localhost
  static const String _apiKey = 'wq_live_your_key_here'; // Replace with env config later

  final Dio _dio;

  ApiClient() : _dio = Dio(BaseOptions(
    baseUrl: _baseUrl,
    headers: {
      'X-API-Key': _apiKey,
      'Content-Type': 'application/json',
    },
  ));

  // --- Patients ---
  
  Future<List<Patient>> getPatients() async {
    try {
      final response = await _dio.get('/patients');
      final data = response.data['data'] as List;
      return data.map((json) => Patient.fromJson(json)).toList();
    } catch (e) {
      throw Exception('Failed to load patients: $e');
    }
  }

  Future<Patient> createPatient(Map<String, dynamic> patientData) async {
    try {
      final response = await _dio.post('/patients', data: patientData);
      return Patient.fromJson(response.data['data']);
    } catch (e) {
      throw Exception('Failed to create patient: $e');
    }
  }

  // --- Sessions ---

  Future<Session> createSession(Map<String, dynamic> sessionData) async {
    try {
      final response = await _dio.post('/sessions', data: sessionData);
      return Session.fromJson(response.data['data']);
    } catch (e) {
      throw Exception('Failed to create session: $e');
    }
  }

  Future<Session> getSession(String sessionId) async {
    try {
      final response = await _dio.get('/sessions/$sessionId');
      return Session.fromJson(response.data['data']);
    } catch (e) {
      throw Exception('Failed to get session: $e');
    }
  }

  // --- Audio ---

  Future<void> uploadAudio(String sessionId, File audioFile) async {
    try {
      String fileName = audioFile.path.split('/').last;
      FormData formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(audioFile.path, filename: fileName),
      });

      await _dio.post(
        '/sessions/$sessionId/audio',
        data: formData,
        options: Options(
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        ),
      );
    } catch (e) {
      throw Exception('Failed to upload audio: $e');
    }
  }

  // --- Notes ---

  Future<List<Note>> getNotes(String sessionId) async {
    try {
      final response = await _dio.get('/sessions/$sessionId/notes');
      final data = response.data['data'] as List;
      return data.map((json) => Note.fromJson(json)).toList();
    } catch (e) {
      throw Exception('Failed to load notes: $e');
    }
  }

  Future<Note> approveNote(String sessionId, String noteId) async {
    try {
      final response = await _dio.post('/sessions/$sessionId/notes/$noteId/approve');
      return Note.fromJson(response.data['data']);
    } catch (e) {
      throw Exception('Failed to approve note: $e');
    }
  }
}

final apiClient = ApiClient();
