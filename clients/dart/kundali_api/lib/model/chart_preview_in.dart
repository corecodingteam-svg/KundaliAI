//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ChartPreviewIn {
  /// Returns a new [ChartPreviewIn] instance.
  ChartPreviewIn({
    required this.birth,
    this.settings,
    this.vargaMethods,
    this.dashaSettings,
    this.panchangSettings,
    this.includeDashaTree = false,
    this.at,
  });

  BirthDetails birth;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  ChartSettings? settings;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  VargaMethods? vargaMethods;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  DashaSettings? dashaSettings;

  /// Sunrise definition and month system (ayanamsa follows `settings`)
  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  PanchangSettings? panchangSettings;

  /// Also return the full Vimshottari (3-level) and Yogini trees
  bool includeDashaTree;

  /// Instant for current dasha and transits (default: now, set by the server)
  DateTime? at;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ChartPreviewIn &&
    other.birth == birth &&
    other.settings == settings &&
    other.vargaMethods == vargaMethods &&
    other.dashaSettings == dashaSettings &&
    other.panchangSettings == panchangSettings &&
    other.includeDashaTree == includeDashaTree &&
    other.at == at;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (birth.hashCode) +
    (settings == null ? 0 : settings!.hashCode) +
    (vargaMethods == null ? 0 : vargaMethods!.hashCode) +
    (dashaSettings == null ? 0 : dashaSettings!.hashCode) +
    (panchangSettings == null ? 0 : panchangSettings!.hashCode) +
    (includeDashaTree.hashCode) +
    (at == null ? 0 : at!.hashCode);

  @override
  String toString() => 'ChartPreviewIn[birth=$birth, settings=$settings, vargaMethods=$vargaMethods, dashaSettings=$dashaSettings, panchangSettings=$panchangSettings, includeDashaTree=$includeDashaTree, at=$at]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'birth'] = this.birth;
    if (this.settings != null) {
      json[r'settings'] = this.settings;
    } else {
      json[r'settings'] = null;
    }
    if (this.vargaMethods != null) {
      json[r'varga_methods'] = this.vargaMethods;
    } else {
      json[r'varga_methods'] = null;
    }
    if (this.dashaSettings != null) {
      json[r'dasha_settings'] = this.dashaSettings;
    } else {
      json[r'dasha_settings'] = null;
    }
    if (this.panchangSettings != null) {
      json[r'panchang_settings'] = this.panchangSettings;
    } else {
      json[r'panchang_settings'] = null;
    }
      json[r'include_dasha_tree'] = this.includeDashaTree;
    if (this.at != null) {
      json[r'at'] = this.at!.toUtc().toIso8601String();
    } else {
      json[r'at'] = null;
    }
    return json;
  }

  /// Returns a new [ChartPreviewIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ChartPreviewIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ChartPreviewIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ChartPreviewIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ChartPreviewIn(
        birth: BirthDetails.fromJson(json[r'birth'])!,
        settings: ChartSettings.fromJson(json[r'settings']),
        vargaMethods: VargaMethods.fromJson(json[r'varga_methods']),
        dashaSettings: DashaSettings.fromJson(json[r'dasha_settings']),
        panchangSettings: PanchangSettings.fromJson(json[r'panchang_settings']),
        includeDashaTree: mapValueOfType<bool>(json, r'include_dasha_tree') ?? false,
        at: mapDateTime(json, r'at', r''),
      );
    }
    return null;
  }

  static List<ChartPreviewIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartPreviewIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartPreviewIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ChartPreviewIn> mapFromJson(dynamic json) {
    final map = <String, ChartPreviewIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ChartPreviewIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ChartPreviewIn-objects as value to a dart map
  static Map<String, List<ChartPreviewIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ChartPreviewIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ChartPreviewIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'birth',
  };
}

