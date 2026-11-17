//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class YogaSection {
  /// Returns a new [YogaSection] instance.
  YogaSection({
    required this.group,
    required this.name,
    required this.present,
    required this.notable,
    this.rules = const [],
  });

  String group;

  String name;

  int present;

  int notable;

  /// Strongest first; cancelled last
  List<ReportRule> rules;

  @override
  bool operator ==(Object other) => identical(this, other) || other is YogaSection &&
    other.group == group &&
    other.name == name &&
    other.present == present &&
    other.notable == notable &&
    _deepEquality.equals(other.rules, rules);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (group.hashCode) +
    (name.hashCode) +
    (present.hashCode) +
    (notable.hashCode) +
    (rules.hashCode);

  @override
  String toString() => 'YogaSection[group=$group, name=$name, present=$present, notable=$notable, rules=$rules]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'group'] = this.group;
      json[r'name'] = this.name;
      json[r'present'] = this.present;
      json[r'notable'] = this.notable;
      json[r'rules'] = this.rules;
    return json;
  }

  /// Returns a new [YogaSection] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static YogaSection? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "YogaSection[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "YogaSection[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return YogaSection(
        group: mapValueOfType<String>(json, r'group')!,
        name: mapValueOfType<String>(json, r'name')!,
        present: mapValueOfType<int>(json, r'present')!,
        notable: mapValueOfType<int>(json, r'notable')!,
        rules: ReportRule.listFromJson(json[r'rules']),
      );
    }
    return null;
  }

  static List<YogaSection> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <YogaSection>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = YogaSection.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, YogaSection> mapFromJson(dynamic json) {
    final map = <String, YogaSection>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = YogaSection.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of YogaSection-objects as value to a dart map
  static Map<String, List<YogaSection>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<YogaSection>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = YogaSection.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'group',
    'name',
    'present',
    'notable',
    'rules',
  };
}

