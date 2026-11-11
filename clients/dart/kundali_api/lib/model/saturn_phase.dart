//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class SaturnPhase {
  /// Returns a new [SaturnPhase] instance.
  SaturnPhase({
    required this.kind,
    this.phase,
    required this.start,
    required this.end,
    this.segments = const [],
    this.retrogradePeriods = const [],
  });

  SaturnPhaseKindEnum kind;

  /// Sade Sati phase 1 (12th), 2 (1st), 3 (2nd)
  int? phase;

  DateTime start;

  DateTime end;

  /// Sign-by-sign stays, including retrograde exits and re-entries
  List<SaturnSegment> segments;

  /// Saturn's retrograde spans overlapping this period (clipped)
  List<TimeWindow> retrogradePeriods;

  @override
  bool operator ==(Object other) => identical(this, other) || other is SaturnPhase &&
    other.kind == kind &&
    other.phase == phase &&
    other.start == start &&
    other.end == end &&
    _deepEquality.equals(other.segments, segments) &&
    _deepEquality.equals(other.retrogradePeriods, retrogradePeriods);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (phase == null ? 0 : phase!.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (segments.hashCode) +
    (retrogradePeriods.hashCode);

  @override
  String toString() => 'SaturnPhase[kind=$kind, phase=$phase, start=$start, end=$end, segments=$segments, retrogradePeriods=$retrogradePeriods]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
    if (this.phase != null) {
      json[r'phase'] = this.phase;
    } else {
      json[r'phase'] = null;
    }
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
      json[r'segments'] = this.segments;
      json[r'retrograde_periods'] = this.retrogradePeriods;
    return json;
  }

  /// Returns a new [SaturnPhase] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static SaturnPhase? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "SaturnPhase[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "SaturnPhase[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return SaturnPhase(
        kind: SaturnPhaseKindEnum.fromJson(json[r'kind'])!,
        phase: mapValueOfType<int>(json, r'phase'),
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        segments: SaturnSegment.listFromJson(json[r'segments']),
        retrogradePeriods: TimeWindow.listFromJson(json[r'retrograde_periods']),
      );
    }
    return null;
  }

  static List<SaturnPhase> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SaturnPhase>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SaturnPhase.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, SaturnPhase> mapFromJson(dynamic json) {
    final map = <String, SaturnPhase>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = SaturnPhase.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of SaturnPhase-objects as value to a dart map
  static Map<String, List<SaturnPhase>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<SaturnPhase>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = SaturnPhase.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'start',
    'end',
  };
}


class SaturnPhaseKindEnum {
  /// Instantiate a new enum with the provided [value].
  const SaturnPhaseKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const sadeSati = SaturnPhaseKindEnum._(r'sade_sati');
  static const kantaka = SaturnPhaseKindEnum._(r'kantaka');
  static const ashtama = SaturnPhaseKindEnum._(r'ashtama');

  /// List of all possible values in this [enum][SaturnPhaseKindEnum].
  static const values = <SaturnPhaseKindEnum>[
    sadeSati,
    kantaka,
    ashtama,
  ];

  static SaturnPhaseKindEnum? fromJson(dynamic value) => SaturnPhaseKindEnumTypeTransformer().decode(value);

  static List<SaturnPhaseKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SaturnPhaseKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SaturnPhaseKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [SaturnPhaseKindEnum] to String,
/// and [decode] dynamic data back to [SaturnPhaseKindEnum].
class SaturnPhaseKindEnumTypeTransformer {
  factory SaturnPhaseKindEnumTypeTransformer() => _instance ??= const SaturnPhaseKindEnumTypeTransformer._();

  const SaturnPhaseKindEnumTypeTransformer._();

  String encode(SaturnPhaseKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a SaturnPhaseKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  SaturnPhaseKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'sade_sati': return SaturnPhaseKindEnum.sadeSati;
        case r'kantaka': return SaturnPhaseKindEnum.kantaka;
        case r'ashtama': return SaturnPhaseKindEnum.ashtama;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [SaturnPhaseKindEnumTypeTransformer] instance.
  static SaturnPhaseKindEnumTypeTransformer? _instance;
}


