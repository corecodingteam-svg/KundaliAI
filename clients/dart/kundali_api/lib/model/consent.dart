//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Consent {
  /// Returns a new [Consent] instance.
  Consent({
    required this.trainingConsent,
    required this.consentTextVersion,
    required this.updatedAt,
  });

  bool trainingConsent;

  String consentTextVersion;

  DateTime updatedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Consent &&
    other.trainingConsent == trainingConsent &&
    other.consentTextVersion == consentTextVersion &&
    other.updatedAt == updatedAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (trainingConsent.hashCode) +
    (consentTextVersion.hashCode) +
    (updatedAt.hashCode);

  @override
  String toString() => 'Consent[trainingConsent=$trainingConsent, consentTextVersion=$consentTextVersion, updatedAt=$updatedAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'training_consent'] = this.trainingConsent;
      json[r'consent_text_version'] = this.consentTextVersion;
      json[r'updated_at'] = this.updatedAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [Consent] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Consent? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Consent[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Consent[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Consent(
        trainingConsent: mapValueOfType<bool>(json, r'training_consent')!,
        consentTextVersion: mapValueOfType<String>(json, r'consent_text_version')!,
        updatedAt: mapDateTime(json, r'updated_at', r'')!,
      );
    }
    return null;
  }

  static List<Consent> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Consent>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Consent.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Consent> mapFromJson(dynamic json) {
    final map = <String, Consent>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Consent.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Consent-objects as value to a dart map
  static Map<String, List<Consent>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Consent>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Consent.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'training_consent',
    'consent_text_version',
    'updated_at',
  };
}

