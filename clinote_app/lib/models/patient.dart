class Patient {
  final String patientId;
  final String fullName;
  final String dob;
  final String? nhsNumber;
  final String? email;
  final String? phone;
  final String? assignedTo;
  final int sessionCount;
  final bool isActive;
  final String createdAt;
  final String updatedAt;

  Patient({
    required this.patientId,
    required this.fullName,
    required this.dob,
    this.nhsNumber,
    this.email,
    this.phone,
    this.assignedTo,
    required this.sessionCount,
    required this.isActive,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Patient.fromJson(Map<String, dynamic> json) {
    return Patient(
      patientId: json['patient_id'] as String,
      fullName: json['full_name'] as String,
      dob: json['dob'] as String,
      nhsNumber: json['nhs_number'] as String?,
      email: json['email'] as String?,
      phone: json['phone'] as String?,
      assignedTo: json['assigned_to'] as String?,
      sessionCount: json['session_count'] as int? ?? 0,
      isActive: json['is_active'] as bool? ?? true,
      createdAt: json['created_at'] as String? ?? '',
      updatedAt: json['updated_at'] as String? ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'patient_id': patientId,
      'full_name': fullName,
      'dob': dob,
      'nhs_number': nhsNumber,
      'email': email,
      'phone': phone,
      'assigned_to': assignedTo,
      'session_count': sessionCount,
      'is_active': isActive,
      'created_at': createdAt,
      'updated_at': updatedAt,
    };
  }
}
