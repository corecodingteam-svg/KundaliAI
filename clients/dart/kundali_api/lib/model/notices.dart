//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Notices {
  /// Returns a new [Notices] instance.
  Notices({
    required this.privacy,
    required this.trainingConsent,
    required this.grievanceContact,
    required this.deletionDays,
  });

  Notice privacy;

  Notice trainingConsent;

  /// Grievance officer contact
  String grievanceContact;

  /// Account deletion completes within this many days
  int deletionDays;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Notices &&
    other.privacy == privacy &&
    other.trainingConsent == trainingConsent &&
    other.grievanceContact == grievanceContact &&
    other.deletionDays == deletionDays;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (privacy.hashCode) +
    (trainingConsent.hashCode) +
    (grievanceContact.hashCode) +
    (deletionDays.hashCode);

  @override
  String toString() => 'Notices[privacy=$privacy, trainingConsent=$trainingConsent, grievanceContact=$grievanceContact, deletionDays=$deletionDays]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'privacy'] = this.privacy;
      json[r'training_consent'] = this.trainingConsent;
      json[r'grievance_contact'] = this.grievanceContact;
      json[r'deletion_days'] = this.deletionDays;
    return json;
  }

  /// Returns a new [Notices] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Notices? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Notices[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Notices[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Notices(
        privacy: Notice.fromJson(json[r'privacy'])!,
        trainingConsent: Notice.fromJson(json[r'training_consent'])!,
        grievanceContact: mapValueOfType<String>(json, r'grievance_contact')!,
        deletionDays: mapValueOfType<int>(json, r'deletion_days')!,
      );
    }
    return null;
  }

  static List<Notices> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Notices>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Notices.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Notices> mapFromJson(dynamic json) {
    final map = <String, Notices>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Notices.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Notices-objects as value to a dart map
  static Map<String, List<Notices>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Notices>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Notices.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'privacy',
    'training_consent',
    'grievance_contact',
    'deletion_days',
  };
}

