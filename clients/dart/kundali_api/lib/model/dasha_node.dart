//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaNode {
  /// Returns a new [DashaNode] instance.
  DashaNode({
    required this.name,
    required this.lord,
    required this.level,
    required this.start,
    required this.end,
    this.children = const [],
  });

  String name;

  String lord;

  int level;

  DateTime start;

  DateTime end;

  List<DashaNode> children;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaNode &&
    other.name == name &&
    other.lord == lord &&
    other.level == level &&
    other.start == start &&
    other.end == end &&
    _deepEquality.equals(other.children, children);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (name.hashCode) +
    (lord.hashCode) +
    (level.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (children.hashCode);

  @override
  String toString() => 'DashaNode[name=$name, lord=$lord, level=$level, start=$start, end=$end, children=$children]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'name'] = this.name;
      json[r'lord'] = this.lord;
      json[r'level'] = this.level;
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
      json[r'children'] = this.children;
    return json;
  }

  /// Returns a new [DashaNode] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaNode? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaNode[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaNode[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaNode(
        name: mapValueOfType<String>(json, r'name')!,
        lord: mapValueOfType<String>(json, r'lord')!,
        level: mapValueOfType<int>(json, r'level')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        children: DashaNode.listFromJson(json[r'children']),
      );
    }
    return null;
  }

  static List<DashaNode> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaNode>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaNode.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaNode> mapFromJson(dynamic json) {
    final map = <String, DashaNode>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaNode.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaNode-objects as value to a dart map
  static Map<String, List<DashaNode>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaNode>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaNode.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'name',
    'lord',
    'level',
    'start',
    'end',
  };
}

