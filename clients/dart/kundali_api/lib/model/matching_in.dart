//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MatchingIn {
  /// Returns a new [MatchingIn] instance.
  MatchingIn({
    required this.brideProfileId,
    required this.groomProfileId,
  });

  String brideProfileId;

  String groomProfileId;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MatchingIn &&
    other.brideProfileId == brideProfileId &&
    other.groomProfileId == groomProfileId;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (brideProfileId.hashCode) +
    (groomProfileId.hashCode);

  @override
  String toString() => 'MatchingIn[brideProfileId=$brideProfileId, groomProfileId=$groomProfileId]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'bride_profile_id'] = this.brideProfileId;
      json[r'groom_profile_id'] = this.groomProfileId;
    return json;
  }

  /// Returns a new [MatchingIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MatchingIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MatchingIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MatchingIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MatchingIn(
        brideProfileId: mapValueOfType<String>(json, r'bride_profile_id')!,
        groomProfileId: mapValueOfType<String>(json, r'groom_profile_id')!,
      );
    }
    return null;
  }

  static List<MatchingIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MatchingIn> mapFromJson(dynamic json) {
    final map = <String, MatchingIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MatchingIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MatchingIn-objects as value to a dart map
  static Map<String, List<MatchingIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MatchingIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MatchingIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'bride_profile_id',
    'groom_profile_id',
  };
}

