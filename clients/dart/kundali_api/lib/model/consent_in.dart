//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ConsentIn {
  /// Returns a new [ConsentIn] instance.
  ConsentIn({
    required this.trainingConsent,
    required this.consentTextVersion,
  });

  bool trainingConsent;

  String consentTextVersion;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ConsentIn &&
    other.trainingConsent == trainingConsent &&
    other.consentTextVersion == consentTextVersion;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (trainingConsent.hashCode) +
    (consentTextVersion.hashCode);

  @override
  String toString() => 'ConsentIn[trainingConsent=$trainingConsent, consentTextVersion=$consentTextVersion]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'training_consent'] = this.trainingConsent;
      json[r'consent_text_version'] = this.consentTextVersion;
    return json;
  }

  /// Returns a new [ConsentIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ConsentIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ConsentIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ConsentIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ConsentIn(
        trainingConsent: mapValueOfType<bool>(json, r'training_consent')!,
        consentTextVersion: mapValueOfType<String>(json, r'consent_text_version')!,
      );
    }
    return null;
  }

  static List<ConsentIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ConsentIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ConsentIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ConsentIn> mapFromJson(dynamic json) {
    final map = <String, ConsentIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ConsentIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ConsentIn-objects as value to a dart map
  static Map<String, List<ConsentIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ConsentIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ConsentIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'training_consent',
    'consent_text_version',
  };
}

