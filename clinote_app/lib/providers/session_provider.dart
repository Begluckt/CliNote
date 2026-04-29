import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/session.dart';
import '../services/api_client.dart';

class SessionState {
  final Session? currentSession;
  final bool isLoading;
  final String? error;

  SessionState({this.currentSession, this.isLoading = false, this.error});

  SessionState copyWith({Session? currentSession, bool? isLoading, String? error}) {
    return SessionState(
      currentSession: currentSession ?? this.currentSession,
      isLoading: isLoading ?? this.isLoading,
      error: error ?? this.error,
    );
  }
}

class SessionNotifier extends StateNotifier<SessionState> {
  SessionNotifier() : super(SessionState());

  Future<void> createSession(String patientId, String sessionType) async {
    state = state.copyWith(isLoading: true, error: null);
    try {
      final sessionData = {
        'patient_id': patientId,
        'session_type': sessionType,
        'flags': {
          'is_urgent': false,
          'requires_review': true,
          'follow_up_needed': false,
        }
      };
      
      final session = await apiClient.createSession(sessionData);
      state = state.copyWith(currentSession: session, isLoading: false);
    } catch (e) {
      state = state.copyWith(error: e.toString(), isLoading: false);
    }
  }

  Future<void> refreshSession() async {
    if (state.currentSession == null) return;
    try {
      final session = await apiClient.getSession(state.currentSession!.sessionId);
      state = state.copyWith(currentSession: session);
    } catch (e) {
      // Don't override state with error on silent refresh, just log or ignore
    }
  }

  void clearSession() {
    state = SessionState();
  }
}

final sessionProvider = StateNotifierProvider<SessionNotifier, SessionState>((ref) {
  return SessionNotifier();
});
