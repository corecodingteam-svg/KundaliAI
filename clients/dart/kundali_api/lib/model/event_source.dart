//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Who reported a life event.
class EventSource {
  /// Instantiate a new enum with the provided [value].
  const EventSource._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const user = EventSource._(r'user');
  static const astrologer = EventSource._(r'astrologer');
  static const import_ = EventSource._(r'import');

  /// List of all possible values in this [enum][EventSource].
  static const values = <EventSource>[
    user,
    astrologer,
    import_,
  ];

  static EventSource? fromJson(dynamic value) => EventSourceTypeTransformer().decode(value);

  static List<EventSource> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <EventSource>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = EventSource.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [EventSource] to String,
/// and [decode] dynamic data back to [EventSource].
class EventSourceTypeTransformer {
  factory EventSourceTypeTransformer() => _instance ??= const EventSourceTypeTransformer._();

  const EventSourceTypeTransformer._();

  String encode(EventSource data) => data.value;

  /// Decodes a [dynamic value][data] to a EventSource.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  EventSource? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'user': return EventSource.user;
        case r'astrologer': return EventSource.astrologer;
        case r'import': return EventSource.import_;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [EventSourceTypeTransformer] instance.
  static EventSourceTypeTransformer? _instance;
}

