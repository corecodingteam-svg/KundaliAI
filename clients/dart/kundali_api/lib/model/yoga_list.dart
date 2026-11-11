//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class YogaList {
  /// Returns a new [YogaList] instance.
  YogaList({
    this.items = const [],
    required this.rulesetVersion,
    required this.disclaimer,
  });

  List<LocalizedRule> items;

  String rulesetVersion;

  /// Guidance-only disclaimer in the response language (always present)
  String disclaimer;

  @override
  bool operator ==(Object other) => identical(this, other) || other is YogaList &&
    _deepEquality.equals(other.items, items) &&
    other.rulesetVersion == rulesetVersion &&
    other.disclaimer == disclaimer;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (items.hashCode) +
    (rulesetVersion.hashCode) +
    (disclaimer.hashCode);

  @override
  String toString() => 'YogaList[items=$items, rulesetVersion=$rulesetVersion, disclaimer=$disclaimer]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'items'] = this.items;
      json[r'ruleset_version'] = this.rulesetVersion;
      json[r'disclaimer'] = this.disclaimer;
    return json;
  }

  /// Returns a new [YogaList] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static YogaList? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "YogaList[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "YogaList[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return YogaList(
        items: LocalizedRule.listFromJson(json[r'items']),
        rulesetVersion: mapValueOfType<String>(json, r'ruleset_version')!,
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
      );
    }
    return null;
  }

  static List<YogaList> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <YogaList>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = YogaList.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, YogaList> mapFromJson(dynamic json) {
    final map = <String, YogaList>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = YogaList.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of YogaList-objects as value to a dart map
  static Map<String, List<YogaList>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<YogaList>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = YogaList.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'items',
    'ruleset_version',
    'disclaimer',
  };
}

