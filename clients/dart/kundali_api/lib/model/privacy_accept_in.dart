//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PrivacyAcceptIn {
  /// Returns a new [PrivacyAcceptIn] instance.
  PrivacyAcceptIn({
    required this.privacyNoticeVersion,
  });

  String privacyNoticeVersion;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PrivacyAcceptIn &&
    other.privacyNoticeVersion == privacyNoticeVersion;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (privacyNoticeVersion.hashCode);

  @override
  String toString() => 'PrivacyAcceptIn[privacyNoticeVersion=$privacyNoticeVersion]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'privacy_notice_version'] = this.privacyNoticeVersion;
    return json;
  }

  /// Returns a new [PrivacyAcceptIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PrivacyAcceptIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PrivacyAcceptIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PrivacyAcceptIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PrivacyAcceptIn(
        privacyNoticeVersion: mapValueOfType<String>(json, r'privacy_notice_version')!,
      );
    }
    return null;
  }

  static List<PrivacyAcceptIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PrivacyAcceptIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PrivacyAcceptIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PrivacyAcceptIn> mapFromJson(dynamic json) {
    final map = <String, PrivacyAcceptIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PrivacyAcceptIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PrivacyAcceptIn-objects as value to a dart map
  static Map<String, List<PrivacyAcceptIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PrivacyAcceptIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PrivacyAcceptIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'privacy_notice_version',
  };
}

