//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class VargaChart {
  /// Returns a new [VargaChart] instance.
  VargaChart({
    required this.division,
    required this.method,
    required this.lagna,
    this.lagnaVargottama,
    this.planets = const [],
  });

  int division;

  /// Calculation method used, e.g. parashari
  String method;

  VargaPlacement lagna;

  bool? lagnaVargottama;

  List<VargaPlanet> planets;

  @override
  bool operator ==(Object other) => identical(this, other) || other is VargaChart &&
    other.division == division &&
    other.method == method &&
    other.lagna == lagna &&
    other.lagnaVargottama == lagnaVargottama &&
    _deepEquality.equals(other.planets, planets);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (division.hashCode) +
    (method.hashCode) +
    (lagna.hashCode) +
    (lagnaVargottama == null ? 0 : lagnaVargottama!.hashCode) +
    (planets.hashCode);

  @override
  String toString() => 'VargaChart[division=$division, method=$method, lagna=$lagna, lagnaVargottama=$lagnaVargottama, planets=$planets]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'division'] = this.division;
      json[r'method'] = this.method;
      json[r'lagna'] = this.lagna;
    if (this.lagnaVargottama != null) {
      json[r'lagna_vargottama'] = this.lagnaVargottama;
    } else {
      json[r'lagna_vargottama'] = null;
    }
      json[r'planets'] = this.planets;
    return json;
  }

  /// Returns a new [VargaChart] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static VargaChart? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "VargaChart[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "VargaChart[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return VargaChart(
        division: mapValueOfType<int>(json, r'division')!,
        method: mapValueOfType<String>(json, r'method')!,
        lagna: VargaPlacement.fromJson(json[r'lagna'])!,
        lagnaVargottama: mapValueOfType<bool>(json, r'lagna_vargottama'),
        planets: VargaPlanet.listFromJson(json[r'planets']),
      );
    }
    return null;
  }

  static List<VargaChart> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaChart>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaChart.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, VargaChart> mapFromJson(dynamic json) {
    final map = <String, VargaChart>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = VargaChart.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of VargaChart-objects as value to a dart map
  static Map<String, List<VargaChart>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<VargaChart>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = VargaChart.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'division',
    'method',
    'lagna',
    'planets',
  };
}

