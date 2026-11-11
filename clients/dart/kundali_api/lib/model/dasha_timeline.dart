//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaTimeline {
  /// Returns a new [DashaTimeline] instance.
  DashaTimeline({
    this.nextCursor,
    required this.system,
    required this.levels,
    this.items = const [],
  });

  /// Pass as ?cursor= to get the next page; null on the last page
  String? nextCursor;

  DashaSystem system;

  int levels;

  List<DashaPeriod> items;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaTimeline &&
    other.nextCursor == nextCursor &&
    other.system == system &&
    other.levels == levels &&
    _deepEquality.equals(other.items, items);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (nextCursor == null ? 0 : nextCursor!.hashCode) +
    (system.hashCode) +
    (levels.hashCode) +
    (items.hashCode);

  @override
  String toString() => 'DashaTimeline[nextCursor=$nextCursor, system=$system, levels=$levels, items=$items]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.nextCursor != null) {
      json[r'next_cursor'] = this.nextCursor;
    } else {
      json[r'next_cursor'] = null;
    }
      json[r'system'] = this.system;
      json[r'levels'] = this.levels;
      json[r'items'] = this.items;
    return json;
  }

  /// Returns a new [DashaTimeline] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaTimeline? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaTimeline[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaTimeline[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaTimeline(
        nextCursor: mapValueOfType<String>(json, r'next_cursor'),
        system: DashaSystem.fromJson(json[r'system'])!,
        levels: mapValueOfType<int>(json, r'levels')!,
        items: DashaPeriod.listFromJson(json[r'items']),
      );
    }
    return null;
  }

  static List<DashaTimeline> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaTimeline>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaTimeline.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaTimeline> mapFromJson(dynamic json) {
    final map = <String, DashaTimeline>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaTimeline.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaTimeline-objects as value to a dart map
  static Map<String, List<DashaTimeline>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaTimeline>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaTimeline.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'system',
    'levels',
    'items',
  };
}

